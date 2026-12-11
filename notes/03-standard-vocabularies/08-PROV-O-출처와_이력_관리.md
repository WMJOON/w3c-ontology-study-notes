---
title: V8. PROV-O — 출처와 이력(Provenance) 표준 어휘
module: V8
parent: "../../docs/04-목차.md"
prev: "[27-V7-SKOS](07-SKOS-개념과_용어_관리.md)"
next: "[29-V9-ORG](09-ORG-조직과_소속_관리.md)"
estimated_time: 10분
status: draft
updated: 2026-12-08
tags: [학습자료, 온톨로지, 어휘, PROV-O, V8]
---

# V8. PROV-O (Provenance Ontology)

> **소요 시간**: 약 10분 · **접두사**: `prov:` · **이전**: [27-V7-SKOS](07-SKOS-개념과_용어_관리.md) · **다음**: [29-V9-ORG](09-ORG-조직과_소속_관리.md)

## 한 줄 정의
**PROV-O**는 데이터나 문서가 **무엇을 재료로(`used`), 어떤 작업을 거쳐(`Activity`), 누가(`Agent`), 언제(`generatedAtTime`) 만들어 냈는지** 출처와 생성 이력(Provenance)을 기록하는 W3C 표준 어휘다.

- **답하는 질문**: "이 사실(또는 리포트)은 어디서 왔으며, 믿을 수 있는가?"
- **비유**: 데이터의 **원산지 표시 + 작업 이력서(Audit Trail)**.

---

## 1. PROV-O의 3대 기둥과 핵심 관계

PROV-O는 세 가지 클래스(**Entity · Activity · Agent**)와 그 사이를 잇는 관계로 모든 출처를 설명한다.

```mermaid
flowchart LR
    E1["prov:Entity<br/>원본 보고서 (재료)"]
    A["prov:Activity<br/>경쟁사 위협도 평가 작업"]
    E2["prov:Entity<br/>위협도 평가 결과 (산출물)"]
    AG["prov:Agent<br/>전략팀 담당자 / AI 모델"]

    E2 -->|prov:wasGeneratedBy| A
    A -->|prov:used| E1
    E2 -->|prov:wasDerivedFrom| E1
    E2 -->|prov:wasAttributedTo| AG
    A -->|prov:wasAssociatedWith| AG
```

### 자주 만나는 핵심 어휘 8개

| 어휘 | 자연어 뜻 | 경쟁사 사례 예 |
|------|-----------|----------------|
| **`prov:Entity`** | 추적 대상이 되는 데이터·문서·산출물 | 경쟁사 A 위협도 평가 기록, 원본 뉴스 기사 |
| **`prov:Activity`** | 산출물을 만들거나 변환한 작업·실행 | 2026 Q4 경쟁사 리서치, LLM 추출 파이프라인 실행 |
| **`prov:Agent`** | 작업을 수행하거나 책임을 지는 주체 (사람·조직·소프트웨어) | 전략팀 홍길동, `extractor-v2` 에이전트 |
| **`prov:wasGeneratedBy`** | 이 산출물은 **어떤 활동**에서 생성되었는가 | 평가 기록 → 2026 Q4 리서치 활동 |
| **`prov:used`** | 그 활동은 **어떤 원본 재료**를 사용했는가 | 리서치 활동 → 원본 IR 보고서 |
| **`prov:wasDerivedFrom`** | 이 데이터는 **어느 원본에서 파생**되었는가 | 요약 리포트 → 원본 보고서 |
| **`prov:wasAttributedTo`** | 이 산출물의 **책임 주체(작성자/출처)**는 누구인가 | 평가 기록 → 전략팀 담당자 |
| **`prov:generatedAtTime`** | **언제** 생성되었는가 (타임스탬프) | `"2026-12-08T10:00:00Z"^^xsd:dateTime` |

---

## 2. 짧은 예시 읽기

```turtle
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix ex:   <https://example.org/copilot#> .

ex:eval-2026q4  a                     prov:Entity ;                         # 추적 대상 산출물
                ex:about              ex:competitor-a ;                     # 평가 대상: 경쟁사 A
                ex:threatLevel        "high" ;                              # 평가 결과: high
                prov:generatedAtTime  "2026-12-08T10:00:00Z"^^xsd:dateTime ;# 생성 시각 (UTC)
                prov:wasGeneratedBy   ex:q4-analysis-run ;                  # 어느 작업에서 나왔나
                prov:wasDerivedFrom   ex:ir-report-2026 ;                   # 어느 원본에서 파생됐나
                prov:wasAttributedTo  ex:strategy-team .                    # 책임 주체(작성자)

ex:q4-analysis-run  a                       prov:Activity ;                 # 수행한 작업(활동)
                    prov:used               ex:ir-report-2026 ;             # 사용한 원본 자료
                    prov:wasAssociatedWith  ex:strategy-team .              # 작업을 수행한 주체

ex:strategy-team  a  prov:Agent , prov:Organization .                       # 주체 유형: 조직
```

---

## 3. 왜 AI·리서치 실무에서 PROV-O가 필수인가

데이터에 `경쟁사 A 위협도 = high`라는 값만 달랑 적혀 있으면, 3개월 뒤 회의에서 반드시 이런 질문이 나온다.
- *"이거 누가 `high`라고 판단한 거예요? 사람이 검토한 건가요, AI가 뽑은 건가요?"*
- *"작년 자료 기준인가요, 이번 분기 공시 기준인가요?"*

PROV-O를 붙여 두면 **사람이 검증한 사실과 AI 모델이 자동 추출한 후보를 명확히 구분**할 수 있고, 원본 문서가 수정되거나 폐기되었을 때 **영향받는 파생 결론(`prov:wasDerivedFrom`)을 즉시 역추적**할 수 있다.

---

## 4. 먼저 예측해보기 (Predict)
> AI 파이프라인이 뉴스 기사(`ex:news-01`)를 읽어 경쟁사 A의 신규 투자 사실(`ex:claim-01`)을 자동 추출했다.
> 그런데 며칠 뒤 `ex:news-01`이 오보로 판명되어 삭제해야 한다.
>
> **질문**: PROV-O의 어떤 관계를 따라가면 오보(`ex:news-01`)에 근거해 만들어진 모든 파생 주장(`ex:claim-01` 등)을 빠짐없이 찾아 무효화할 수 있을까?

**확인 및 해설**

- **정답**: **`prov:wasDerivedFrom`** (또는 `prov:wasGeneratedBy` → `prov:used` 경로)를 역추적하면 된다.
- **SPARQL로 확인하는 모습**:
  ```sparql
  # 자연어: 오보 기사(ex:news-01)에서 직접 또는 연쇄적으로 파생된 모든 주장(?claim)을 찾아라
  SELECT ?claim WHERE { ?claim prov:wasDerivedFrom+ ex:news-01 . }
  ```
- **실무 가치**: 이 한 줄의 추적이 가능하면, AI가 생성한 잘못된 지식이 지식 베이스 전체로 번지는 것을 막고 문제의 원본에서 파생된 항목만 정밀하게 회수할 수 있다.

> [!note] 개발·데이터 관점 짚고 가기: 주체(Agent) 세분화
> PROV-O는 `prov:Agent`의 하위 클래스로 `prov:Person`(사람), `prov:Organization`(조직), `prov:SoftwareAgent`(스크립트·LLM 에이전트)를 기본 제공한다. 이를 통해 "AI(`SoftwareAgent`)가 생성한 초안"과 "담당자(`Person`)가 최종 승인한 정본"을 온톨로지 레벨에서 깔끔하게 분리해 감사(Audit)할 수 있다.
>
> **함께 보기 (사전 계획·워크플로우 확장):** `PROV-O`는 이미 일어난 실행 이력에 집중하며 `prov:Plan`의 내부 단계 구조는 정의하지 않는다. 워크플로우의 단계(`Step`)와 입출력 슬롯(`Variable`)까지 모델링하려면 커뮤니티 확장 어휘인 [C1. P-Plan](../04-community-vocabularies/01-P-Plan-워크플로우와_계획_표현.md)을 함께 사용한다.


---

## 5. 전체 어휘 한눈에 보기 (참고용)

W3C PROV-O(`http://www.w3.org/ns/prov#`)의 **Starting Point(기본)** · **Expanded(확장)** · **Qualified(상세화)** 전체 어휘를 항목별로 정리했다.

| 어휘 | 구분 | 설명 |
|---|---|---|
| `prov:Entity` | Starting · 클래스 | 추적 대상이 되는 데이터·문서·산출물 |
| `prov:Activity` | Starting · 클래스 | 산출물을 생성·사용·변환하는 작업 또는 실행 |
| `prov:Agent` | Starting · 클래스 | 작업 수행이나 산출물에 책임을 지는 주체 |
| `prov:wasGeneratedBy` | Starting · 속성 | 산출물이 어느 활동에서 생성되었는지 연결 |
| `prov:wasDerivedFrom` | Starting · 속성 | 산출물이 어느 원본 산출물에서 파생되었는지 연결 |
| `prov:wasAttributedTo` | Starting · 속성 | 산출물의 책임 주체(작성자·기관) 연결 |
| `prov:used` | Starting · 속성 | 활동이 입력 재료로 사용한 산출물 연결 |
| `prov:wasInformedBy` | Starting · 속성 | 활동 A가 활동 B의 산출물을 거쳐 정보를 전달받음 |
| `prov:wasAssociatedWith` | Starting · 속성 | 활동을 수행하거나 관여한 주체 연결 |
| `prov:actedOnBehalfOf` | Starting · 속성 | 주체 A가 주체 B의 위임을 받아 행동함 |
| `prov:startedAtTime` | Starting · 속성 | 활동이 시작된 시각 (`xsd:dateTime`) |
| `prov:endedAtTime` | Starting · 속성 | 활동이 종료된 시각 (`xsd:dateTime`) |
| `prov:Person` | Expanded · 클래스 | 사람 주체 (`prov:Agent` 하위) |
| `prov:Organization` | Expanded · 클래스 | 조직·기관 주체 (`prov:Agent` 하위) |
| `prov:SoftwareAgent` | Expanded · 클래스 | 소프트웨어·스크립트·AI 에이전트 주체 (`prov:Agent` 하위) |
| `prov:Collection` | Expanded · 클래스 | 여러 `Entity`를 담는 묶음 산출물 |
| `prov:EmptyCollection` | Expanded · 클래스 | 구성원이 없는 빈 컬렉션 |
| `prov:Bundle` | Expanded · 클래스 | 출처 기록(Provenance) 자체를 묶어 출처를 다시 붙이는 번들 |
| `prov:Location` | Expanded · 클래스 | 물리적·지리적·논리적 위치 |
| `prov:generatedAtTime` | Expanded · 속성 | 산출물이 생성된 시각 (`xsd:dateTime`) |
| `prov:invalidatedAtTime` | Expanded · 속성 | 산출물이 폐기·무효화된 시각 |
| `prov:wasInvalidatedBy` | Expanded · 속성 | 산출물을 무효화·삭제한 활동 |
| `prov:generated` | Expanded · 속성 | `wasGeneratedBy`의 역관계 (활동 → 산출물) |
| `prov:invalidated` | Expanded · 속성 | `wasInvalidatedBy`의 역관계 (활동 → 무효화된 산출물) |
| `prov:wasRevisionOf` | Expanded · 속성 | 이전 버전의 개정판임을 표시 (`wasDerivedFrom` 하위) |
| `prov:wasQuotedFrom` | Expanded · 속성 | 원본의 일부를 직접 인용했음을 표시 |
| `prov:hadPrimarySource` | Expanded · 속성 | 1차 원천 자료임을 표시 |
| `prov:alternateOf` | Expanded · 속성 | 같은 현실 대상을 다른 관점/시점으로 표현한 두 `Entity` |
| `prov:specializationOf` | Expanded · 속성 | 더 구체적인 기간/버전으로 한정된 `Entity` |
| `prov:hadMember` | Expanded · 속성 | `Collection`에 포함된 개별 `Entity` 연결 |
| `prov:wasStartedBy` | Expanded · 속성 | 활동을 촉발(트리거)한 `Entity` |
| `prov:wasEndedBy` | Expanded · 속성 | 활동을 종료시킨 `Entity` |
| `prov:influenced` | Expanded · 속성 | 모든 PROV 영향 관계의 최상위 속성 |
| `prov:atLocation` | Expanded · 속성 | 개체·활동·주체의 위치 연결 |
| `prov:value` | Expanded · 속성 | `Entity`가 담고 있는 직접 리터럴 값 |
| `prov:Influence` | Qualified · 클래스 | 모든 관계 상세화(Qualification) 노드의 상위 클래스 |
| `prov:EntityInfluence` | Qualified · 클래스 | `Entity`가 영향을 준 상세화 노드 상위 클래스 |
| `prov:ActivityInfluence` | Qualified · 클래스 | `Activity`가 영향을 준 상세화 노드 상위 클래스 |
| `prov:AgentInfluence` | Qualified · 클래스 | `Agent`가 영향을 준 상세화 노드 상위 클래스 |
| `prov:Generation` | Qualified · 클래스 | `wasGeneratedBy`에 시각·역할을 붙이는 상세화 노드 |
| `prov:Usage` | Qualified · 클래스 | `used`에 사용 시점·역할을 붙이는 상세화 노드 |
| `prov:Communication` | Qualified · 클래스 | `wasInformedBy`의 상세화 노드 |
| `prov:Start` | Qualified · 클래스 | `wasStartedBy`의 상세화 노드 |
| `prov:End` | Qualified · 클래스 | `wasEndedBy`의 상세화 노드 |
| `prov:Invalidation` | Qualified · 클래스 | `wasInvalidatedBy`의 상세화 노드 |
| `prov:Derivation` | Qualified · 클래스 | `wasDerivedFrom`의 상세화 노드 |
| `prov:Revision` | Qualified · 클래스 | `wasRevisionOf`의 상세화 노드 |
| `prov:Quotation` | Qualified · 클래스 | `wasQuotedFrom`의 상세화 노드 |
| `prov:PrimarySource` | Qualified · 클래스 | `hadPrimarySource`의 상세화 노드 |
| `prov:Attribution` | Qualified · 클래스 | `wasAttributedTo`의 상세화 노드 |
| `prov:Association` | Qualified · 클래스 | `wasAssociatedWith`에 계획(`Plan`)·역할을 붙이는 상세화 노드 |
| `prov:Delegation` | Qualified · 클래스 | `actedOnBehalfOf`의 상세화 노드 |
| `prov:Plan` | Qualified · 클래스 | 활동이 따르는 절차·계획 (내부 단계 구조는 `P-Plan` 등 확장 사용) |
| `prov:Role` | Qualified · 클래스 | 주체나 산출물이 활동에서 맡은 구체적 역할 |
| `prov:InstantaneousEvent` | Qualified · 클래스 | 생성·사용·시작·종료·무효화 등 순간 사건 상위 클래스 |
| `prov:wasInfluencedBy` | Qualified · 속성 | `influenced`의 역관계 |
| `prov:qualifiedInfluence` | Qualified · 속성 | 모든 `qualified*` 속성의 상위 속성 |
| `prov:qualifiedGeneration` | Qualified · 속성 | `Entity` → `Generation` 상세화 노드 연결 |
| `prov:qualifiedUsage` | Qualified · 속성 | `Activity` → `Usage` 상세화 노드 연결 |
| `prov:qualifiedCommunication` | Qualified · 속성 | `Activity` → `Communication` 상세화 노드 연결 |
| `prov:qualifiedStart` | Qualified · 속성 | `Activity` → `Start` 상세화 노드 연결 |
| `prov:qualifiedEnd` | Qualified · 속성 | `Activity` → `End` 상세화 노드 연결 |
| `prov:qualifiedInvalidation` | Qualified · 속성 | `Entity` → `Invalidation` 상세화 노드 연결 |
| `prov:qualifiedDerivation` | Qualified · 속성 | `Entity` → `Derivation` 상세화 노드 연결 |
| `prov:qualifiedRevision` | Qualified · 속성 | `Entity` → `Revision` 상세화 노드 연결 |
| `prov:qualifiedQuotation` | Qualified · 속성 | `Entity` → `Quotation` 상세화 노드 연결 |
| `prov:qualifiedPrimarySource` | Qualified · 속성 | `Entity` → `PrimarySource` 상세화 노드 연결 |
| `prov:qualifiedAttribution` | Qualified · 속성 | `Entity` → `Attribution` 상세화 노드 연결 |
| `prov:qualifiedAssociation` | Qualified · 속성 | `Activity` → `Association` 상세화 노드 연결 |
| `prov:qualifiedDelegation` | Qualified · 속성 | `Agent` → `Delegation` 상세화 노드 연결 |
| `prov:influencer` | Qualified · 속성 | 상세화 노드에서 영향 원천을 가리키는 상위 속성 |
| `prov:entity` | Qualified · 속성 | 상세화 노드에서 대상 `Entity` 연결 |
| `prov:activity` | Qualified · 속성 | 상세화 노드에서 대상 `Activity` 연결 |
| `prov:agent` | Qualified · 속성 | 상세화 노드에서 대상 `Agent` 연결 |
| `prov:hadPlan` | Qualified · 속성 | `Association`에서 활동이 따른 `prov:Plan` 연결 |
| `prov:hadRole` | Qualified · 속성 | 상세화 노드에서 역할(`prov:Role`) 지정 |
| `prov:hadActivity` | Qualified · 속성 | 파생·시작·종료 등에 관여한 보조 `Activity` 연결 |
| `prov:hadGeneration` | Qualified · 속성 | `Derivation`이 참조하는 `Generation` 연결 |
| `prov:hadUsage` | Qualified · 속성 | `Derivation`이 참조하는 `Usage` 연결 |
| `prov:atTime` | Qualified · 속성 | `InstantaneousEvent`가 일어난 시각 지정 |

> 공식 스펙: [W3C PROV-O: The PROV Ontology](https://www.w3.org/TR/prov-o/)
---

> **다음 어휘로 이동**: [29-V9-ORG](09-ORG-조직과_소속_관리.md) — 이제 도메인 표준 어휘 사례로 넘어가, 조직·부서·역할을 표현하는 **W3C ORG**를 살펴본다.
