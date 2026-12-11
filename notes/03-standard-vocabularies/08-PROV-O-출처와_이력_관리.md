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

W3C PROV-O(`http://www.w3.org/ns/prov#`)는 난이도에 따라 **Starting Point(기본)** → **Expanded(확장)** → **Qualified(관계 상세화)** 3단계로 구성된다.

| 범주 | 어휘 목록 | 요약 역할 |
|------|-----------|-----------|
| **Starting Point (기본 3기둥·관계)** | `prov:Entity`, `prov:Activity`, `prov:Agent`, `prov:wasGeneratedBy`, `prov:wasDerivedFrom`, `prov:wasAttributedTo`, `prov:used`, `prov:wasInformedBy`, `prov:wasAssociatedWith`, `prov:actedOnBehalfOf`, `prov:startedAtTime`, `prov:endedAtTime` | 산출물·활동·주체와 기본 출처·파생·위임·실행 시각 관계 |
| **Expanded (확장 클래스)** | `prov:Person`, `prov:Organization`, `prov:SoftwareAgent`, `prov:Collection`, `prov:EmptyCollection`, `prov:Bundle`, `prov:Location` | 주체 유형 세분화, 산출물 묶음, 출처 기록의 묶음(`Bundle`), 위치 |
| **Expanded (확장 속성)** | `prov:generatedAtTime`, `prov:invalidatedAtTime`, `prov:wasInvalidatedBy`, `prov:invalidated`, `prov:generated`, `prov:wasRevisionOf`, `prov:wasQuotedFrom`, `prov:hadPrimarySource`, `prov:alternateOf`, `prov:specializationOf`, `prov:hadMember`, `prov:wasStartedBy`, `prov:wasEndedBy`, `prov:influenced`, `prov:atLocation`, `prov:value` | 개정·인용·1차 출처, 동일 대상의 다른 버전/관점, 무효화 시점, 값 표현 |
| **Qualified (상세화 클래스)** | `prov:Influence`, `prov:EntityInfluence`, `prov:ActivityInfluence`, `prov:AgentInfluence`, `prov:Generation`, `prov:Usage`, `prov:Communication`, `prov:Start`, `prov:End`, `prov:Invalidation`, `prov:Derivation`, `prov:Revision`, `prov:Quotation`, `prov:PrimarySource`, `prov:Attribution`, `prov:Association`, `prov:Delegation`, `prov:Plan`, `prov:Role`, `prov:InstantaneousEvent` | 단순 이항 관계에 역할(`Role`)·계획(`Plan`)·시각 등 부가 정보를 붙이기 위한 중간 노드 |
| **Qualified (상세화 속성)** | `prov:wasInfluencedBy`, `prov:qualifiedInfluence`, `prov:qualifiedGeneration`, `prov:qualifiedUsage`, `prov:qualifiedCommunication`, `prov:qualifiedStart`, `prov:qualifiedEnd`, `prov:qualifiedInvalidation`, `prov:qualifiedDerivation`, `prov:qualifiedRevision`, `prov:qualifiedQuotation`, `prov:qualifiedPrimarySource`, `prov:qualifiedAttribution`, `prov:qualifiedAssociation`, `prov:qualifiedDelegation`, `prov:influencer`, `prov:entity`, `prov:activity`, `prov:agent`, `prov:hadPlan`, `prov:hadRole`, `prov:hadActivity`, `prov:hadGeneration`, `prov:hadUsage`, `prov:atTime` | 개체·활동을 Qualified 중간 노드로 연결하고 세부 역할·계획·시각 지정 |

> 공식 스펙: [W3C PROV-O: The PROV Ontology](https://www.w3.org/TR/prov-o/)
---

> **다음 어휘로 이동**: [29-V9-ORG](09-ORG-조직과_소속_관리.md) — 이제 도메인 표준 어휘 사례로 넘어가, 조직·부서·역할을 표현하는 **W3C ORG**를 살펴본다.
