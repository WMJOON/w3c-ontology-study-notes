# 5. 시나리오 기반 골든셋 온톨로지 예제 (`05-scenario-golden-set/`)

> **상위 목차:** [실습 예제 목록](../README.md) · **전체 목차:** [README](../../../README.md) · **관련 표준 어휘:** [SHACL](../../03-standard-vocabularies/06-SHACL-데이터_검증.md) · [SPARQL](../../03-standard-vocabularies/05-SPARQL-정보_조회.md) · [XSD](../../03-standard-vocabularies/04-XSD-값의_자료형.md) · [P-Plan](../../04-community-vocabularies/01-P-Plan-워크플로우와_계획_표현.md)

AI 상담 챗봇·에이전트의 평가용 **골든셋(Golden Dataset)** 을 엑셀이나 평면 JSON으로 직접 관리하면, 정책이 바뀔 때마다 수백 개 행을 손으로 고치다가 정답 누락·중복 발화·조회 전 정보 유출·리스크 존 불일치가 쌓인다.

이 예제는 **실제 운영 로그가 없는 초기에 정책·API 명세만으로 골든셋 초본(`policy-draft`)을 TTL 정본으로 선언**하고, 운영 투입 뒤에는 **시나리오별 `confidence` 분포 변화(드리프트)와 미등록 `CandidateIntent`(후보 의도)를 감지**해 사람 승인을 거쳐 골든셋을 진화시키는 폐루프 구조를 실습한다.

---

## 폴더 구성

```text
05-scenario-golden-set/
├── README.md                                  # 전체 안내 및 실행 결과 요약
├── ontology/
│   └── scenario-golden-tbox.ttl               # TBox: Scenario · ScenarioBranch · TestCase · LookupAction · ResponseField · RiskZone
├── data/
│   ├── scenarios.ttl                          # 정상 ABox (주문취소·입금확인·배송조회 3시나리오, 5분기, 6테스트케이스)
│   └── violations.ttl                         # 음성 테스트용 위반 ABox 5종 (V1~V5)
├── shapes/
│   └── golden-shapes.ttl                      # SHACL Core + SHACL-SPARQL 품질 게이트
├── queries/
│   ├── 01-골든셋_추출.rq                      # TTL -> 평가용 JSON/CSV 추출 (TestCase 덮어쓰기 COALESCE 적용)
│   ├── 02-중복_발화_탐지.rq                   # 동일 고객 발화 중복 탐지
│   ├── 03-조회순서_선행의존_점검.rq            # 선행 API 누락(모르는 번호로 조회) 점검
│   ├── 04-존_상승_및_커버리지_집계.rq          # 시나리오 · 연동 모드 · 리스크 존별 커버리지 집계
│   ├── 05-신뢰도_분포변화_감지.rq             # 기간별(W48->W49) confidence 하락·저신뢰 비율 급증 감지
│   ├── 06-후보의도_승격대기_조회.rq            # 저신뢰 군집 CandidateIntent 및 검토 상태 조회
│   ├── 07-테스트_전이체인과_커버리지.rq        # TestCase i -> j 전이 및 CoverageType 조회
│   └── 08-세션_컨텍스트_흐름_점검.rq          # 단방향 세션(i -> j -> k) 선행 컨텍스트 완결성 · 비순환 점검
├── scripts/
│   └── build_and_validate_golden.py           # SHACL 검증 + 위반 9종 음성 테스트 + SPARQL 변환 + 드리프트 + 최소 세션 경로
└── docs/
    ├── 01-시나리오_분기와_정답_구조.md         # 왜 JSON/CSV 대신 TTL을 정본으로 두는가?
    ├── 02-SHACL_품질게이트와_음성테스트.md     # @ko vs xsd:string 함정과 틀린 예시로 검증기 검증하기
    ├── 03-초본에서_운영으로_후보의도와_신뢰도_변화.md # 데이터 없는 초본 -> confidence 드리프트 · CandidateIntent 승격 폐루프
    └── 04-테스트_모듈화와_최소_커버리지_설계.md # TestCase i -> j 모듈 전이 + Minimum Set Cover 최소 테스트 집합
```

---

## 핵심 아키텍처 한눈에 보기

```mermaid
flowchart LR
    classDef t fill:#eff6ff,stroke:#2563eb,color:#1e3a8a
    classDef g fill:#ecfdf5,stroke:#059669,color:#065f46
    classDef r fill:#fef2f2,stroke:#dc2626,color:#991b1b

    SC["Scenario<br>(공통 시나리오)"]:::t --> BR["ScenarioBranch<br>(without_api / with_api<br>기본 정답 3종 + RiskZone)"]:::t
    BR --> LK["LookupAction<br>(선행 조회 순서)"]:::t
    LK --> FLD["ResponseField<br>(GET 응답 JSON key)"]:::t
    TC["TestCase<br>(고객 발화 xsd:string<br>특수 발화만 정답 덮어쓰기)"]:::g --> BR
    BR -. "SHACL + SPARQL<br>품질 게이트" .-> GATE["정상 PASS / 위반 5종 차단"]:::r
    TC -. "01-골든셋_추출.rq" .-> OUT["평가용 JSON · CSV<br>(파생 산출물)"]:::g
```

---

## 실행 방법

```bash
# 1) SHACL 검증 + 위반 5종 음성 테스트 + SPARQL 골든셋 추출 요약
python3 notes/02-examples/05-scenario-golden-set/scripts/build_and_validate_golden.py

# 2) 평가용 JSON · CSV 파일로 내보내기
python3 notes/02-examples/05-scenario-golden-set/scripts/build_and_validate_golden.py --out-dir /tmp/golden-out
```

---

## 실행 결과 요약

### 1. 정상 골든셋 검증 (`scenarios.ttl`)
- **SHACL (Core + SPARQL):** `PASS` (위반 `0건`)
- **SPARQL 중복 발화:** `0건` / **선행 조회 누락:** `0건`

### 2. 음성 테스트 (`violations.ttl` 9종 위반 탐지)

| 코드 | 의도적 위반 내용 | 탐지 계층 | 결과 |
|---|---|---|---|
| `V1` | `TC-BAD-LANG`: 발화에 `@ko` 언어 태그 혼재 (`TC-001`과 문장 동일) | **SHACL (`sh:datatype xsd:string`)** | 탐지 완료 |
| `V2` | `TC-BAD-DUP`: `TC-002`와 동일한 `xsd:string` 발화 중복 | **SPARQL (`02-중복_발화_탐지.rq`)** | 탐지 완료 |
| `V3` | `BR-BAD-PREAPI`: `without_api` 분기에서 조회 응답 키(`tracking_number`) 참조 | **SHACL-SPARQL (규칙 B)** | 탐지 완료 |
| `V4` | `BR-BAD-RED`: `Red` 존인데 `handoffToHuman false` | **SHACL-SPARQL (규칙 A)** | 탐지 완료 |
| `V5` | `BR-BAD-MISSING`: 필수 정답 항목 `mustNotInclude` 누락 | **SHACL Core (`sh:minCount 1`)** | 탐지 완료 |
| `V6` | `CAND-BAD-NO-REVIEWER`: 검토자(`reviewedBy`) 없이 `CandidateIntent` 무단 승인 | **SHACL-SPARQL (규칙 D)** | 탐지 완료 |
| `V7` | `TC-BAD-AFTER-RED`: 상담사 이관(`Red`) 종료 뒤에 챗봇 `nextTestCase` 연결 | **SHACL-SPARQL (규칙 E)** | 탐지 완료 |
| `V8` | `TC-BAD-MISSING-CTX`: 선행 턴 확보 없이 `ctx.payment_method` 요구 | **SPARQL (`08-세션_컨텍스트_흐름_점검.rq`)** | 탐지 완료 |
| `V9` | `TC-BAD-TARGET-LEAK`: 대상 변경(`Order_A → Order_B`)인데 같은 DAG(`nextTestCase`) 연결 | **SHACL-SPARQL (규칙 F)** | 탐지 완료 |

### 3. SPARQL 기반 골든셋 추출 결과 (`01-골든셋_추출.rq`)

| ID | 연동 모드 | 리스크 존 (난이도) | 상담사 이관 | 정답 덮어쓰기 | 고객 발화 |
|---|---|---|---|---|---|
| `TC-001` | `without_api` | `Yellow (medium)` | `N` | 상속 | 주문 취소는 언제까지 가능한가요? |
| `TC-002` | `with_api` | `Green (easy)` | `N` | 상속 | 방금 주문한 건 취소하고 싶어요. |
| **`TC-003`** | `with_api` | `Green (easy)` | `N` | **`YES`** | 어제 주문한 거 취소하고 싶은데 카드 환불은 며칠 걸려요? |
| `TC-004` | `with_api` | **`Red (hard)`** | **`Y`** | 상속 | 구매 확정을 잘못 눌렀는데 취소해 주세요. |
| `TC-005` | `with_api` | **`Red (hard)`** | **`Y`** | 상속 | 방금 무통장 입금했는데 왜 계속 결제 대기라고 뜨나요? |
| `TC-006` | `with_api` | `Green (easy)` | `N` | 상속 | 제 택배 지금 어디쯤 오고 있나요? |

### 4. 운영 `Confidence` 분포 변화 및 `CandidateIntent` 감지 (`05·06번 쿼리`)
- **`SC-01` 드리프트 경보 (`DRIFT_ALERT`):** `W48 → W49` 평균 confidence `0.91 → 0.69` (`-0.22`), 저신뢰 비율 `4.0% → 31.0%` (`+27.0%p`) 급증
- **원인 후보 의도 (`CAND-01`, `pending`):** 근접 시나리오 `SC-01`, 표본 `54건`, 평균 conf `0.43` — *"두 개 중에 하나만 취소하면 쓴 쿠폰은 다시 돌려주나요?"*
- **승인 완료 후보 (`CAND-02`, `approved`, 검토자 `pm-kim`):** 근접 시나리오 `SC-03`, 표본 `38건` — 정식 분기 승격 대기

### 5. 단방향 세션 컨텍스트 전달(`TC_i → TC_j → TC_k`) 및 최소 세션 경로 (`07·08번 쿼리`)
- **컨텍스트 전달 체인:** `TC-001` (`ctx.order_id` 확보) → `TC-002` (`ctx.order_status`·`ctx.payment_method` 확보) → `TC-003` (카드 환불 기간 안내)
- **대상 변경 시 새 DAG 전환:** `TC-003(Order_A)` 직후 다른 주문을 묻는 `TC-006(Order_B)`는 `gs:switchesTargetTo`로 컨텍스트를 초기화하고 새 DAG 시작 (동일 DAG 연결 시 `V9` 차단)
- **실행 가능 최소 세션 경로:** 전체 `5개` 세션 중 **`3개` 단방향 세션(`TC-001→TC-002→TC-003`, `TC-001→TC-004`, `TC-005`)만으로 8종 유형 100% + 선행 컨텍스트 전달까지 동시 검증** (`TC-006`, `TC-007` 중복 후보 식별)

---

## 상세 해설 문서

1. [01. 시나리오 분기와 정답 구조](docs/01-시나리오_분기와_정답_구조.md) — 정본 TTL 설계, `without_api` vs `with_api`, `ResponseField` 조회 순서, `TestCase` 덮어쓰기, `Red` 존 상승 규칙
2. [02. SHACL 품질 게이트와 음성 테스트](docs/02-SHACL_품질게이트와_음성테스트.md) — `@ko` vs `xsd:string` 자료형 함정, `rdflib` 리터럴 비교 주의점, 틀린 예시로 검증기 자체를 검증하는 법
3. [03. 데이터 없는 초본에서 운영으로 — CandidateIntent와 Confidence 분포 변화 감지](docs/03-초본에서_운영으로_후보의도와_신뢰도_변화.md) — `policy-draft` 초본에서 시작해 드리프트 감지·후보 의도 포착·사람 승인 승격으로 이어지는 폐루프 운영
4. [04. 테스트 모듈화(TestCase i → j)와 최소 커버리지 설계](docs/04-테스트_모듈화와_최소_커버리지_설계.md) — `gs:nextTestCase` 전이 체인, 종료 상태 SHACL 제약(`V7`), Minimum Set Cover 기반 스모크/전체 회귀 분리
