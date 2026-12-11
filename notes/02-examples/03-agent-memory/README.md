# 3. 에이전트 작업 기억과 실패 기억 분석 (`03-agent-memory/`)

> **상위 안내:** [실습 예제 안내](../README.md) · **이전 예제:** [2. 에이전틱 워크플로우](../02-agentic-workflow/README.md) · **실행 스크립트:** [`scripts/analyze_failure_memory.py`](scripts/analyze_failure_memory.py)
>
> **자매 노트 (통계 · 그래프 이론):** [data-analysis-study-note](https://github.com/WMJOON/data-analysis-study-note)

[**Multi-Swarm Orchestrator (MSO)**](https://github.com/WMJOON/multi-swarm-orchestrator)의 세 번째 계층인 **작업 기억(`work-memory`)**을 온톨로지 개체(**Individuals**)로 선언하고, **실패한 기억**(장애·연쇄 오류·폐기된 결정·미회고 조치)을 `SHACL` · `SPARQL` · **그래프·베이즈 통계**로 분석하는 실습 예제입니다.

---

## 1. 실패 기억 그래프 구조 (`data/memories.ttl`)

결정(`AD`/`UD`) → 실패 이슈(`IN`) → 조치(`TS`) → 회고(`EP`) → 반복 패턴(`PT`) → 운영 원칙(`PR`)으로 이어지는 **인과 사슬과 통찰 승격 사다리**를 개체(Individual)로 선언합니다.

```mermaid
flowchart LR
    classDef dec fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef err fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef fix fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    classDef ins fill:#ecfdf5,stroke:#059669,color:#064e3b
    classDef rel fill:#f3e8ff,stroke:#7c3aed,color:#4c1d95

    AD01["AD_01: 외부 API 동기 호출"]:::dec
    AD02["AD_02: LLM JSON 무검증 적재"]:::dec
    UD01["UD_01: SHACL 실패 시 배포 차단"]:::dec

    IN01["IN_01: 워커 전체 멈춤 (45분)"]:::err
    IN02["IN_02: Retry Storm 차단 (60분)"]:::err
    IN03["IN_03: null 필드 파이프라인 붕괴 (35분)"]:::err
    IN04["IN_04: PDF base64 청킹 폭증 (20분)"]:::err

    TS01["TS_01: 타임아웃 10초"]:::fix
    TS02["TS_02: 지수 백오프"]:::fix
    TS03["TS_03: SHACL 게이트 배치"]:::fix
    TS04["TS_04: placeholder 모드 (미회고!)"]:::fix

    EP01["EP_01: API 장애 회고"]:::ins
    EP02["EP_02: 무검증 입력 회고"]:::ins
    PT01["PT_01: 외부 경계 무방비 신뢰 패턴"]:::ins
    PR01["PR_01: 경계 타임아웃+SHACL 원칙"]:::ins
    RN02["RN_v02: 비동기 큐·게이트 릴리스"]:::rel

    IN01 -->|causedBy| AD01
    IN02 -->|causedBy| IN01
    IN03 -->|causedBy| AD02

    IN01 -->|resolvedBy| TS01
    IN02 -->|resolvedBy| TS02
    IN03 -->|resolvedBy| TS03
    IN04 -->|resolvedBy| TS04

    TS01 -->|analyzedIn| EP01
    TS02 -->|analyzedIn| EP01
    TS03 -->|analyzedIn| EP02
    EP01 -->|showsPattern| PT01
    EP02 -->|showsPattern| PT01
    PT01 -->|crystallizedIn| PR01

    AD01 -.->|invalidatedBy| RN02
    AD02 -.->|invalidatedBy| RN02
    PR01 -.->|verifiedIn| RN02
    UD01 -.->|verifiedIn| RN02
```

---

## 2. 실습 파일 구성 (온톨로지 4종 세트 + 분석 스크립트)

| 폴더 | 파일 | 역할 |
|---|---|---|
| `ontology/` | [memory-tbox.ttl](ontology/memory-tbox.ttl) | **TBox·RBox:** 기억 7종 계층(`Decision`·`IssueNote`·`TroubleShooting`·`Episode`·`Pattern`·`Principle`·`ReleaseNote`), 전이 인과(`wm:causedBy`), 승격(`analyzedIn`·`showsPattern`·`crystallizedIn`), 유효성(`invalidatedBy`·`verifiedIn`) |
| `data/` | [memories.ttl](data/memories.ttl) | **ABox (기억 개체 15종):** 연쇄 장애를 낸 결정(`AD_01`), 무검증 적재 결정(`AD_02`), 미회고 조치(`TS_04`), 승격 완료 원칙(`PR_01`), 릴리스 기준점(`RN_v01`·`RN_v02`) |
| `shapes/` | [memory-shapes.ttl](shapes/memory-shapes.ttl) | **SHACL 검증:** 라벨·생성일·기록주체·컴포넌트 필수, `IssueNote` 심각도·손실시간 제약, `Principle`은 반드시 근거 `Pattern` 필수 (`pyshacl` RDFS 추론 포함 **PASS**) |
| `queries/` | [01-실패_유발_결정_역추적.rq](queries/01-실패_유발_결정_역추적.rq) | `wm:causedBy+` 전이 경로로 1-hop·2-hop 연쇄 실패 이슈 수와 총 손실(분) 집계 |
| `queries/` | [02-미회고_조치_탐지.rq](queries/02-미회고_조치_탐지.rq) | 종결된 `TroubleShooting` 중 아직 `Episode` 회고가 연결되지 않은 기억 누락 탐지 |
| `queries/` | [03-무효화된_기억_점검.rq](queries/03-무효화된_기억_점검.rq) | 새 릴리스(`RN_v02`) 이후 폐기(`invalidatedBy`) vs 유효 재검증(`verifiedIn`) 기억 분리 |
| `scripts/` | [analyze_failure_memory.py](scripts/analyze_failure_memory.py) | **통합 분석:** `pyshacl` 검증 + SPARQL 3종 + 결정별 파급력 + 컴포넌트 베이즈 장애율 + 승격 퍼널 계산 |

---

## 3. 실행 결과 요약

### ① 실패 유발 결정 역추적 (`wm:causedBy+`)

| 결정 개체 | 유형 | 대상 컴포넌트 | 유발 이슈 (전이 포함) | 총 장애 손실 | v0.2 상태 |
|---|---|---|---|---|---|
| **`AD_01`** *(외부 API 동기 호출)* | `AgentDecision` | `crawler` | **`2건`** (`IN_01`, `IN_02` 2-hop 연쇄) | **`105분`** | `invalidatedBy RN_v02` |
| **`AD_02`** *(LLM JSON 무검증 적재)* | `AgentDecision` | `extractor` | `1건` (`IN_03`) | `35분` | `invalidatedBy RN_v02` |
| `UD_01` *(SHACL 실패 시 배포 차단)* | `UserDecision` | `validator` | `0건` | `0분` | `verifiedIn RN_v02` |

### ② 컴포넌트별 베이즈 장애 위험률 (`Beta(1, 5)` 사전 + 10회 실행 관측)

| 컴포넌트 | 관측 이슈 수 | 누적 손실 | **베이즈 사후 장애 확률** | 시사점 |
|---|---|---|---|---|
| **`crawler`** | `3건` | **`125분`** | **`25.0%`** | 외부 경계 취약 1순위 (타임아웃·백오프·placeholder 보강) |
| `extractor` | `1건` | `35분` | `12.5%` | 출력 스키마 검증(SHACL) 필수 |
| `validator` | `0건` | `0분` | `6.2%` | 0건이어도 사전분포 덕에 `0%`로 과신하지 않음 |

```mermaid
xychart-beta
    title "컴포넌트별 베이즈 사후 장애 확률 (%)"
    x-axis ["crawler(3건·125분)", "extractor(1건·35분)", "validator(0건·0분)"]
    y-axis "사후 장애 확률 (%)" 0 --> 30
    bar [25.0, 12.5, 6.2]
```

### ③ 실패 기억 승격 퍼널 & 누락 탐지
- **승격 현황:** 이슈(`IN`) `4건` → 조치(`TS`) `4건` (`100%`) → 회고 연결 조치 **`3/4건` (`75%`)** → 회고(`EP`) `2건` → 패턴(`PT`) `1건` → 원칙(`PR`) `1건`
- **누락 적발 (`02-미회고_조치_탐지.rq`):** **`TS_04`** *(PDF 임베디드 base64 이미지 청킹 폭증 조치)*가 해결은 됐으나 아직 `Episode` 회고로 승격되지 않아, 다음 회고 후보로 자동 추천된다.

---

### 직접 실행해보기
```bash
python3 notes/02-examples/03-agent-memory/scripts/analyze_failure_memory.py
```
