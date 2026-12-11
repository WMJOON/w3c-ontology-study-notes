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
| **`prov:wasAttributedTo`** | 이 산출물의 **책임 주체**(작성자/출처)는 누구인가 | 평가 기록 → 전략팀 담당자 |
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

W3C PROV-O(`http://www.w3.org/ns/prov#`)의 Starting Point · Expanded · Qualified 전체 어휘를 정리했다.

### 자주 사용하는 어휘

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `prov:Entity` | 산출물(개체) | 추적 대상이 되는 데이터·문서·산출물 | `ex:reportV1 a prov:Entity .` |
| `prov:Activity` | 활동(실행) | 산출물을 생성·사용·변환하는 작업 또는 실행 | `ex:run01 a prov:Activity .` |
| `prov:Agent` | 주체(행위자) | 작업 수행이나 산출물에 책임을 지는 주체 | `ex:researcherA a prov:Agent .` |
| `prov:wasGeneratedBy` | 생성 활동 | 산출물이 어느 활동에서 생성되었는지 연결 | `ex:reportV1 prov:wasGeneratedBy ex:run01 .` |
| `prov:wasDerivedFrom` | 파생 원본 | 산출물이 어느 원본 산출물에서 파생되었는지 연결 | `ex:reportV1 prov:wasDerivedFrom ex:rawData .` |
| `prov:wasAttributedTo` | 책임 주체 | 산출물의 작성·책임 주체 연결 | `ex:reportV1 prov:wasAttributedTo ex:strategyTeam .` |
| `prov:used` | 사용 재료 | 활동이 입력 재료로 사용한 산출물 연결 | `ex:run01 prov:used ex:rawData .` |
| `prov:wasAssociatedWith` | 수행 주체 | 활동을 수행하거나 관여한 주체 연결 | `ex:run01 prov:wasAssociatedWith ex:agentBot .` |
| `prov:actedOnBehalfOf` | 위임 대행 | 주체 A가 주체 B의 위임을 받아 행동함 | `ex:agentBot prov:actedOnBehalfOf ex:pmKim .` |
| `prov:startedAtTime` | 시작 시각 | 활동이 시작된 시각 (`xsd:dateTime`) | `ex:run01 prov:startedAtTime "2026-12-10T09:00:00Z"^^xsd:dateTime .` |
| `prov:endedAtTime` | 종료 시각 | 활동이 종료된 시각 (`xsd:dateTime`) | `ex:run01 prov:endedAtTime "2026-12-10T09:15:00Z"^^xsd:dateTime .` |
| `prov:Person` | 사람 주체 | 사람 행위자 (`prov:Agent` 하위) | `ex:pmKim a prov:Person .` |
| `prov:Organization` | 조직 주체 | 조직·기관 행위자 (`prov:Agent` 하위) | `ex:strategyTeam a prov:Organization .` |
| `prov:SoftwareAgent` | 소프트웨어 주체 | 스크립트·시스템·AI 에이전트 (`prov:Agent` 하위) | `ex:agentBot a prov:SoftwareAgent .` |
| `prov:generatedAtTime` | 생성 시각 | 산출물이 생성된 시각 (`xsd:dateTime`) | `ex:reportV1 prov:generatedAtTime "2026-12-10T09:15:00Z"^^xsd:dateTime .` |
| `prov:invalidatedAtTime` | 무효화 시각 | 산출물이 폐기·무효화된 시각 | `ex:oldNews prov:invalidatedAtTime "2026-12-11T10:00:00Z"^^xsd:dateTime .` |
| `prov:wasInvalidatedBy` | 무효화 활동 | 산출물을 폐기·무효화한 활동 | `ex:oldNews prov:wasInvalidatedBy ex:retractRun .` |
| `prov:wasRevisionOf` | 개정 원본 | 이전 버전의 개정판임을 표시 | `ex:reportV2 prov:wasRevisionOf ex:reportV1 .` |
| `prov:wasQuotedFrom` | 인용 원본 | 원본의 일부를 직접 인용했음을 표시 | `ex:quote1 prov:wasQuotedFrom ex:irDoc .` |
| `prov:hadPrimarySource` | 1차 원천 출처 | 1차 원천 자료임을 표시 | `ex:summary prov:hadPrimarySource ex:officialFiling .` |
| `prov:Plan` | 계획 | 활동이 따르는 절차·계획 (내부 단계는 `P-Plan` 확장) | `ex:sopPlan a prov:Plan .` |
| `prov:Role` | 역할 | 주체나 산출물이 활동에서 맡은 구체적 역할 | `ex:reviewerRole a prov:Role .` |

### 기타 어휘

관계 자체에 역할·계획·시각 등을 덧붙이는 **Qualified(상세화)** 패턴과 확장 보조 어휘다. 단순 출처 추적에서는 위 기본 어휘만으로도 충분하다.

| 어휘 | 한글명 | 정의 | 예시 |
|---|---|---|---|
| `prov:wasInformedBy` | 선행 활동 전달 | 활동 A가 활동 B의 산출물을 통해 정보를 전달받음 | `ex:verifyRun prov:wasInformedBy ex:draftRun .` |
| `prov:Collection` | 산출물 묶음 | 여러 `Entity`를 구성원으로 담는 컬렉션 | `ex:q4Dataset a prov:Collection .` |
| `prov:EmptyCollection` | 빈 묶음 | 구성원이 없는 빈 컬렉션 | `ex:initSet a prov:EmptyCollection .` |
| `prov:Bundle` | 출처 번들 | 출처 기록 자체에 출처를 붙이기 위한 묶음 | `ex:auditBundle a prov:Bundle .` |
| `prov:Location` | 위치 | 물리적·지리적·논리적 위치 | `ex:seoulRegion a prov:Location .` |
| `prov:generated` | 생성함(역관계) | `wasGeneratedBy`의 역관계 (활동 → 산출물) | `ex:run01 prov:generated ex:reportV1 .` |
| `prov:invalidated` | 무효화함(역관계) | `wasInvalidatedBy`의 역관계 (활동 → 산출물) | `ex:retractRun prov:invalidated ex:oldNews .` |
| `prov:alternateOf` | 대체 표현 | 같은 현실 대상을 다른 관점/시점으로 표현한 개체 | `ex:priceDec prov:alternateOf ex:priceNov .` |
| `prov:specializationOf` | 특정화 표현 | 더 구체적인 기간·버전으로 한정된 개체 | `ex:priceDec prov:specializationOf ex:pricePage .` |
| `prov:hadMember` | 컬렉션 구성원 | `Collection`에 포함된 개별 `Entity` 연결 | `ex:q4Dataset prov:hadMember ex:rawData .` |
| `prov:wasStartedBy` | 시작 촉발물 | 활동을 트리거(시작)한 `Entity` | `ex:run01 prov:wasStartedBy ex:triggerReq .` |
| `prov:wasEndedBy` | 종료 촉발물 | 활동을 종료시킨 `Entity` | `ex:run01 prov:wasEndedBy ex:stopSignal .` |
| `prov:influenced` | 영향 줌(최상위) | 모든 PROV 영향 관계의 최상위 속성 | `ex:rawData prov:influenced ex:reportV1 .` |
| `prov:atLocation` | 위치 지정 | 개체·활동·주체의 위치 연결 | `ex:run01 prov:atLocation ex:seoulRegion .` |
| `prov:value` | 직접 값 | `Entity`가 담고 있는 직접 리터럴 값 | `ex:quote1 prov:value "매출 15% 성장"@ko .` |
| `prov:Influence` | 영향 상세화(상위) | 모든 Qualified 관계 상세화 노드의 상위 클래스 | `_:inf a prov:Influence .` |
| `prov:EntityInfluence` | 개체 영향 상세화 | `Entity`가 영향을 준 상세화 노드 상위 클래스 | `_:u a prov:EntityInfluence .` |
| `prov:ActivityInfluence` | 활동 영향 상세화 | `Activity`가 영향을 준 상세화 노드 상위 클래스 | `_:g a prov:ActivityInfluence .` |
| `prov:AgentInfluence` | 주체 영향 상세화 | `Agent`가 영향을 준 상세화 노드 상위 클래스 | `_:a a prov:AgentInfluence .` |
| `prov:Generation` | 생성 상세화 | `wasGeneratedBy`에 시각·역할을 붙이는 노드 | `[ a prov:Generation ; prov:activity ex:run01 ]` |
| `prov:Usage` | 사용 상세화 | `used`에 사용 시점·역할을 붙이는 노드 | `[ a prov:Usage ; prov:entity ex:rawData ]` |
| `prov:Communication` | 전달 상세화 | `wasInformedBy`의 상세화 노드 | `[ a prov:Communication ; prov:activity ex:draftRun ]` |
| `prov:Start` | 시작 상세화 | `wasStartedBy`의 상세화 노드 | `[ a prov:Start ; prov:entity ex:triggerReq ]` |
| `prov:End` | 종료 상세화 | `wasEndedBy`의 상세화 노드 | `[ a prov:End ; prov:entity ex:stopSignal ]` |
| `prov:Invalidation` | 무효화 상세화 | `wasInvalidatedBy`의 상세화 노드 | `[ a prov:Invalidation ; prov:activity ex:retractRun ]` |
| `prov:Derivation` | 파생 상세화 | `wasDerivedFrom`의 상세화 노드 | `[ a prov:Derivation ; prov:entity ex:rawData ]` |
| `prov:Revision` | 개정 상세화 | `wasRevisionOf`의 상세화 노드 | `[ a prov:Revision ; prov:entity ex:reportV1 ]` |
| `prov:Quotation` | 인용 상세화 | `wasQuotedFrom`의 상세화 노드 | `[ a prov:Quotation ; prov:entity ex:irDoc ]` |
| `prov:PrimarySource` | 1차 출처 상세화 | `hadPrimarySource`의 상세화 노드 | `[ a prov:PrimarySource ; prov:entity ex:officialFiling ]` |
| `prov:Attribution` | 귀속 상세화 | `wasAttributedTo`에 역할을 붙이는 노드 | `[ a prov:Attribution ; prov:agent ex:pmKim ]` |
| `prov:Association` | 관여 상세화 | `wasAssociatedWith`에 계획·역할을 붙이는 노드 | `[ a prov:Association ; prov:agent ex:bot ; prov:hadPlan ex:plan1 ]` |
| `prov:Delegation` | 위임 상세화 | `actedOnBehalfOf`의 상세화 노드 | `[ a prov:Delegation ; prov:agent ex:pmKim ]` |
| `prov:InstantaneousEvent` | 순간 사건 | 생성·사용·시작·종료·무효화 등 순간 사건 상위 클래스 | `prov:Generation rdfs:subClassOf prov:InstantaneousEvent .` |
| `prov:wasInfluencedBy` | 영향 받음(역관계) | `influenced`의 역관계 | `ex:reportV1 prov:wasInfluencedBy ex:rawData .` |
| `prov:qualifiedInfluence` | 상세화 연결(상위) | 모든 `qualified*` 속성의 상위 속성 | `prov:qualifiedUsage rdfs:subPropertyOf prov:qualifiedInfluence .` |
| `prov:qualifiedGeneration` | 생성 상세화 연결 | `Entity` → `Generation` 노드 연결 | `ex:reportV1 prov:qualifiedGeneration _:gen1 .` |
| `prov:qualifiedUsage` | 사용 상세화 연결 | `Activity` → `Usage` 노드 연결 | `ex:run01 prov:qualifiedUsage _:use1 .` |
| `prov:qualifiedCommunication` | 전달 상세화 연결 | `Activity` → `Communication` 노드 연결 | `ex:verifyRun prov:qualifiedCommunication _:comm1 .` |
| `prov:qualifiedStart` | 시작 상세화 연결 | `Activity` → `Start` 노드 연결 | `ex:run01 prov:qualifiedStart _:st1 .` |
| `prov:qualifiedEnd` | 종료 상세화 연결 | `Activity` → `End` 노드 연결 | `ex:run01 prov:qualifiedEnd _:end1 .` |
| `prov:qualifiedInvalidation` | 무효화 상세화 연결 | `Entity` → `Invalidation` 노드 연결 | `ex:oldNews prov:qualifiedInvalidation _:inv1 .` |
| `prov:qualifiedDerivation` | 파생 상세화 연결 | `Entity` → `Derivation` 노드 연결 | `ex:reportV1 prov:qualifiedDerivation _:der1 .` |
| `prov:qualifiedRevision` | 개정 상세화 연결 | `Entity` → `Revision` 노드 연결 | `ex:reportV2 prov:qualifiedRevision _:rev1 .` |
| `prov:qualifiedQuotation` | 인용 상세화 연결 | `Entity` → `Quotation` 노드 연결 | `ex:quote1 prov:qualifiedQuotation _:quo1 .` |
| `prov:qualifiedPrimarySource` | 1차 출처 상세화 연결 | `Entity` → `PrimarySource` 노드 연결 | `ex:summary prov:qualifiedPrimarySource _:ps1 .` |
| `prov:qualifiedAttribution` | 귀속 상세화 연결 | `Entity` → `Attribution` 노드 연결 | `ex:reportV1 prov:qualifiedAttribution _:attr1 .` |
| `prov:qualifiedAssociation` | 관여 상세화 연결 | `Activity` → `Association` 노드 연결 | `ex:run01 prov:qualifiedAssociation _:assoc1 .` |
| `prov:qualifiedDelegation` | 위임 상세화 연결 | `Agent` → `Delegation` 노드 연결 | `ex:bot prov:qualifiedDelegation _:del1 .` |
| `prov:influencer` | 영향 원천(상위) | 상세화 노드에서 영향 원천을 가리키는 상위 속성 | `prov:entity rdfs:subPropertyOf prov:influencer .` |
| `prov:entity` | 대상 산출물 | 상세화 노드에서 대상 `Entity` 연결 | `_:use1 prov:entity ex:rawData .` |
| `prov:activity` | 대상 활동 | 상세화 노드에서 대상 `Activity` 연결 | `_:gen1 prov:activity ex:run01 .` |
| `prov:agent` | 대상 주체 | 상세화 노드에서 대상 `Agent` 연결 | `_:assoc1 prov:agent ex:bot .` |
| `prov:hadPlan` | 준수 계획 | `Association`에서 활동이 따른 `prov:Plan` 연결 | `_:assoc1 prov:hadPlan ex:sopPlan .` |
| `prov:hadRole` | 수행 역할 | 상세화 노드에서 `prov:Role` 지정 | `_:assoc1 prov:hadRole ex:reviewerRole .` |
| `prov:hadActivity` | 관여 활동 | 파생·시작·종료 등에 관여한 보조 `Activity` 연결 | `_:der1 prov:hadActivity ex:run01 .` |
| `prov:hadGeneration` | 연관 생성 | `Derivation`이 참조하는 `Generation` 연결 | `_:der1 prov:hadGeneration _:gen1 .` |
| `prov:hadUsage` | 연관 사용 | `Derivation`이 참조하는 `Usage` 연결 | `_:der1 prov:hadUsage _:use1 .` |
| `prov:atTime` | 발생 시각 | `InstantaneousEvent`가 일어난 시각 지정 | `_:use1 prov:atTime "2026-12-10T09:05:00Z"^^xsd:dateTime .` |

> 공식 스펙: [W3C PROV-O: The PROV Ontology](https://www.w3.org/TR/prov-o/)

---

> **다음 어휘로 이동**: [29-V9-ORG](09-ORG-조직과_소속_관리.md) — 이제 도메인 표준 어휘 사례로 넘어가, 조직·부서·역할을 표현하는 **W3C ORG**를 살펴본다.
