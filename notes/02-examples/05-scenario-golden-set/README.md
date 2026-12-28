# 5. 시나리오 · 세션 기반 골든셋 온톨로지 예제 (`05-scenario-golden-set/`)

> **상위 목차:** [실습 예제 목록](../README.md) · **전체 목차:** [README](../../../README.md) · **관련 표준 어휘:** [SHACL](../../03-standard-vocabularies/06-SHACL-데이터_검증.md) · [SPARQL](../../03-standard-vocabularies/05-SPARQL-정보_조회.md) · [XSD](../../03-standard-vocabularies/04-XSD-값의_자료형.md) · [P-Plan](../../04-community-vocabularies/01-P-Plan-워크플로우와_계획_표현.md)

상담 챗봇 골든셋을 엑셀이나 평면 JSON으로 직접 관리하면 정책이 바뀔 때마다 정답 불일치·본인 확인 전 조회값 노출·중복 발화·대상 혼선이 쌓인다.

이 예제는 **데이터 없는 초기에 정책·API 명세만으로 골든셋 초본(`policy-draft`)을 TTL 정본으로 선언**하고, **질문(`Utterance`) → 의도(`Intent`) → 시나리오(`Scenario`) → 분기(`ScenarioBranch`)** 4계층과 **`White / Gray / Red`** 응답 범위, **`TestSession` / `TestTurn`** 단방향 세션(본인 확인 → 대상 확인 → 조회·답변/이관), **대상 변경 시 새 DAG 전환**, **운영 `confidence` 분포 변화·`CandidateIntent` 승격**까지 하나의 실행 가능한 온톨로지로 통합한다.

---

## 핵심 아키텍처 한눈에 보기

```mermaid
flowchart LR
    classDef d fill:#eff6ff,stroke:#2563eb,color:#1e3a8a
    classDef g fill:#ecfdf5,stroke:#059669,color:#065f46
    classDef w fill:#fef3c7,stroke:#d97706,color:#92400e

    U["Utterance<br>(고객 질문 / 대화 중 대답)<br>xsd:string 통일"]:::d --> I["Intent<br>(의도 · 대분류)"]:::d
    I --> SC["Scenario<br>(공통 시나리오)"]:::d
    SC --> BR["ScenarioBranch<br>(White · Gray · Red<br>기본 정답 3종)"]:::d
    SES["TestSession / TestTurn<br>(T1 -> T2 -> T3 단방향<br>컨텍스트 전달 · 대상 전환)"]:::g --> BR
    BR -. "SHACL + SPARQL<br>음성 테스트 8종" .-> OUT["표준 10개 열<br>JSON · CSV 추출"]:::g
    SC -. "W48 -> W49<br>ConfidenceSnapshot" .-> CAND["CandidateIntent<br>(사람 승인 reviewedBy)"]:::w
```

---

## 실행 방법

```bash
# 1) SHACL 검증 + 위반 8종 음성 테스트 + 표준 10개 열 추출 + 드리프트 + 최소 세션 커버리지
python3 notes/02-examples/05-scenario-golden-set/scripts/build_and_validate_golden.py

# 2) 표준 10개 열 JSON · CSV 파일 저장
python3 notes/02-examples/05-scenario-golden-set/scripts/build_and_validate_golden.py --out-dir /tmp/golden-out
```

---

## 실행 결과 요약

### 1. 정상 검증 (`scenarios.ttl`)
- **SHACL:** `PASS` (`0건`) · **중복 발화:** `0건` · **선행조회 누락:** `0건` · **세션 컨텍스트 누락/순환:** `0건`

### 2. 음성 테스트 (`violations.ttl` 8종 위반 탐지)

| 코드 | 의도적 위반 내용 | 탐지 계층 | 결과 |
|---|---|---|---|
| `V1` | `UTT-BAD-LANG`: 발화에 `@ko` 언어 태그 혼재 (`xsd:string` 통일 위반) | **SHACL (`sh:datatype xsd:string`)** | 탐지 완료 |
| `V2` | `UTT-BAD-DUP`: `UTT-04`와 동일한 `xsd:string` 발화 중복 | **SPARQL (`02-중복_발화_탐지.rq`)** | 탐지 완료 |
| `V3` | `TURN-BAD-PREVERIFY`: 본인 확인 통과 전(`verificationPassed false`) 조회 분기 노출 | **SHACL-SPARQL (규칙 B)** | 탐지 완료 |
| `V4` | `BR-BAD-RED`: `Red` 존인데 `handoffToHuman false` | **SHACL-SPARQL (규칙 A)** | 탐지 완료 |
| `V5` | `BR-BAD-MISSING`: 필수 금지 지시문(`mustNotInclude`) 누락 | **SHACL Core (`sh:minCount 1`)** | 탐지 완료 |
| `V6` | `CAND-BAD-NO-REVIEWER`: 검토자(`reviewedBy`) 없이 `CandidateIntent` 무단 승인 | **SHACL-SPARQL (규칙 D)** | 탐지 완료 |
| `V7` | `TURN-BAD-AFTER-HANDOFF`: 상담원 연결 뒤에 후속 챗봇 턴(`nextTurn`) 연결 | **SHACL-SPARQL (규칙 C)** | 탐지 완료 |
| `V8` | `TURN-BAD-TARGET-LEAK`: 대상 변경(`Order_A → Order_B`)인데 같은 세션 DAG 연결 + 선행 컨텍스트 누락 | **SHACL (규칙 D) + SPARQL (`08번`)** | 탐지 완료 |

### 3. 표준 10개 열 추출 결과 (`01-골든셋_추출.rq`)
`test_id`, `category`, `difficulty`, `conversation_history`, `user_message`, `mock_context`, `expected_action`, `must_include`, `must_not_include`, `ideal_response` 10개 열로 자동 변환된다.

| `test_id` | 응답 범위 (난이도) | `expected_action` | `user_message` |
|---|---|---|---|
| `SES-01/T1` | `Gray (medium)` | `request_verification_form` | 제 택배 언제 와요? |
| `SES-01/T2` | `Gray (medium)` | `LookupOrder` | `(본인 확인 양식 입력)` |
| `SES-01/T3` | `Gray (medium)` | `LookupOrder -> LookupShipment` | 2번이요 |
| `SES-02/T1` | `White (easy)` | `LookupOrder -> LookupShipment` | 어제 시킨 무선 키보드 배송 끝났나요? |
| `SES-02/T2` | `Red (hard)` | `handoff_to_agent` | 그럼 그냥 취소해 주세요 |
| `SES-03/T1` | `Gray (medium)` | `handoff_to_agent` | `(본인 확인 양식 3회 불일치)` |
| `SES-04/T1` | `White (easy)` | `LookupOrder -> LookupShipment` | 배송 어디쯤 왔는지 확인해 주세요 |

### 4. 운영 `Confidence` 드리프트 · `CandidateIntent` · 최소 세션 커버리지
- **`SC-01` 드리프트 (`DRIFT_ALERT`):** `W48 → W49` 평균 conf `0.92 → 0.71` (`-0.21`), 저신뢰 비율 `4.0% → 29.0%` (`+25.0%p`) → 근접 후보 의도 `CAND-01`("출고 전에 배송지 주소를 다른 곳으로 바꿀 수 있나요?", `pending`, 62건) 포착
- **최소 실행 세션 집합:** 전체 4개 세션 중 **`3개`(`SES-01(V5)`, `SES-02(V9)`, `SES-03(V8)`)만으로 6종 유형 100% + 단방향 컨텍스트 전달 검증** (`SES-04(DUP)` 중복 후보 식별)
- **대상 변경 새 DAG 전환:** `SES-01(Order_A) =/=> SES-02(Order_B)` (컨텍스트 초기화)

---

## 상세 해설 문서

1. [01. 시나리오 분기와 정답 구조](docs/01-시나리오_분기와_정답_구조.md) — `질문 → 의도 → 시나리오 → 분기` 4계층, `White/Gray/Red`, `mock_context` 부재 사실 미발화 원칙, 표준 10개 열 추출
2. [02. SHACL 품질 게이트와 음성 테스트](docs/02-SHACL_품질게이트와_음성테스트.md) — `@ko` vs `xsd:string` 함정, 본인 확인 통과 전 조회 금지(`V3`), 틀린 예시 8종으로 검증기 검증하기
3. [03. 데이터 없는 초본에서 운영으로 — CandidateIntent와 Confidence 분포 변화 감지](docs/03-초본에서_운영으로_후보의도와_신뢰도_변화.md) — `policy-draft` 초본에서 시작해 드리프트 감지·후보 의도 포착·사람 승인 승격으로 이어지는 폐루프 운영
4. [04. 테스트 모듈화(TestSession/TestTurn)와 최소 커버리지 설계](docs/04-테스트_모듈화와_최소_커버리지_설계.md) — 단방향 세션 컨텍스트 전달(`T1 → T2 → T3`), 대상 변경 시 새 DAG 전환(`V8`), 최소 실행 세션 집합
