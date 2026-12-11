---
title: C1. P-Plan — 워크플로우와 계획(Plan) 표현 커뮤니티 확장 어휘
module: C1
parent: "../../docs/04-목차.md"
prev: "[C0. 커뮤니티 어휘 지도](00-INDEX-커뮤니티_어휘_지도.md)"
next: "[부록. 용어사전과 참고자료](../01-concepts/appendix-용어사전_참고자료.md)"
estimated_time: 10분
status: draft
updated: 2026-12-11
tags: [학습자료, 온톨로지, 어휘, 커뮤니티어휘, P-Plan, PROV-O, 워크플로우, C1]
---

# C1. P-Plan (Ontology for Provenance and Plans)

> **소요 시간**: 약 10분 · **접두사**: `p-plan:` (`<http://purl.org/net/p-plan#>`) · **성격**: W3C PROV-O 커뮤니티 확장 어휘 *(비공식 표준)*  
> **이전**: [C0. 커뮤니티 어휘 지도](00-INDEX-커뮤니티_어휘_지도.md) · **다음**: [부록. 용어사전과 참고자료](../01-concepts/appendix-용어사전_참고자료.md)

## 한 줄 정의
**P-Plan**은 W3C 표준 [PROV-O](../03-standard-vocabularies/08-PROV-O-출처와_이력_관리.md)가 비워 둔 **사전 계획(워크플로우의 단계 `Step`·입출력 슬롯 `Variable`·선후 순서)**을 표현하고, 이를 **실제 실행 이력(`prov:Activity`·`prov:Entity`)과 1:1로 연결**해 주는 커뮤니티 확장 어휘다.

- **답하는 질문**: "이 작업은 원래 **어떤 설계도(단계와 입출력 규칙)**에 따라 실행되었으며, 설계상 어떤 단계와 산출물에 해당하는가?"
- **비유**: `PROV-O`가 **실제로 요리한 뒤 남긴 조리 일지**라면, `P-Plan`은 **레시피(공정표)**와 **조리 일지를 서로 연결하는 색인**이다.

> [!note] 공식 표준과의 구분
> `P-Plan`은 W3C Recommendation(공식 표준)이 아니라, W3C PROV-O 작업에 참여했던 연구자들(Daniel Garijo, Yolanda Gil — OEG / USC ISI)이 제안한 **학술·커뮤니티 확장 어휘**다. 구조가 가볍고 PROV-O와 정합성이 높아 과학 워크플로우·AI 파이프라인 실무에서 사실상 대표적인 Plan 확장 모델로 널리 재사용된다. [P-Plan 공식 명세](https://vocab.linkeddata.es/p-plan/)

---

## 1. 설계 층(P-Plan)과 실행 층(PROV-O)의 연결 구조

`PROV-O`는 "무엇이 이미 실행되었는가(*retrospective provenance*)"에 집중하고, 계획 자체는 `prov:Plan`이라는 껍데기 클래스만 제공한다. `P-Plan`은 이 위에 **사전 계획(*prospective provenance*)** 계층을 얹어 두 층을 깔끔하게 분리한다.

```mermaid
flowchart TB
    subgraph DESIGN["설계 층 (P-Plan · 무엇을 어떻게 할 것인가)"]
        direction LR
        PL["p-plan:Plan<br/>경쟁사 보고서 워크플로우"]
        V1["p-plan:Variable<br/>원자료 슬롯"]
        S1["p-plan:Step<br/>1단계: 수집"]
        V2["p-plan:Variable<br/>보고서 슬롯"]
        S2["p-plan:Step<br/>2단계: 보고서 작성"]

        S1 -->|p-plan:hasInputVar| V1
        S1 -->|p-plan:hasOutputVar| V2
        S2 -->|p-plan:hasInputVar| V2
        S2 -->|p-plan:isPrecededBy| S1
        S1 -.->|p-plan:isStepOfPlan| PL
        S2 -.->|p-plan:isStepOfPlan| PL
    end

    subgraph EXEC["실행 층 (PROV-O · 실제로 무엇이 일어났는가)"]
        direction LR
        E1["prov:Entity<br/>A사 12월 원자료.csv"]
        A1["prov:Activity<br/>12/10 수집 실행 #1"]
        E2["prov:Entity<br/>비교보고서_v1.md"]
        A2["prov:Activity<br/>12/10 작성 실행 #1"]

        A1 -->|prov:used| E1
        E2 -->|prov:wasGeneratedBy| A2
        A2 -->|prov:used| E1
    end

    A1 -.->|p-plan:correspondsToStep| S1
    A2 -.->|p-plan:correspondsToStep| S2
    E1 -.->|p-plan:correspondsToVariable| V1
    E2 -.->|p-plan:correspondsToVariable| V2
```

### 자주 만나는 핵심 어휘 9개

| 어휘 | 자연어 뜻 | 역할 층위 | 워크플로우 사례 예 |
|------|-----------|-----------|-------------------|
| **`p-plan:Plan`** | 전체 워크플로우·절차 설계도 (`prov:Plan` 하위 클래스) | 설계 층 | 경쟁사 비교 보고서 제작 워크플로우 |
| **`p-plan:Step`** | 계획 안의 개별 작업 단계 | 설계 층 | 1단계: 가격 수집, 2단계: 보고서 작성 |
| **`p-plan:Variable`** | 단계가 주고받는 입력·출력 데이터 슬롯(추상 정의) | 설계 층 | `RawPriceVar`(원자료 슬롯), `ReportVar`(보고서 슬롯) |
| **`p-plan:isStepOfPlan`** | 이 단계는 **어느 계획(`Plan`)에 속하는가** | 설계 층 | 수집 단계 → 경쟁사 보고서 워크플로우 |
| **`p-plan:isVariableOfPlan`** | 이 변수는 **어느 계획(`Plan`)에 속하는가** | 설계 층 | `ReportVar` → 경쟁사 보고서 워크플로우 |
| **`p-plan:isPrecededBy`** | 이 단계는 **어느 선행 단계 뒤에** 오는가 | 설계 층 | 보고서 작성 단계 → 가격 수집 단계 |
| **`p-plan:hasInputVar` / `hasOutputVar`** | 단계가 **어떤 변수 슬롯을 입력/출력**으로 쓰는가 | 설계 층 | 작성 단계 → 입력 `RawPriceVar`, 출력 `ReportVar` |
| **`p-plan:correspondsToStep`** | 실제 실행(`prov:Activity`)이 **어느 설계 단계(`Step`)의 실행인가** | 설계↔실행 연결 | 12/10 수집 실행 #1 → 가격 수집 단계 |
| **`p-plan:correspondsToVariable`** | 실제 산출물(`prov:Entity`)이 **어느 변수 슬롯(`Variable`)의 인스턴스인가** | 설계↔실행 연결 | `비교보고서_v1.md` → `ReportVar` |

---

## 2. 짧은 예시 읽기

아래는 **설계도(`p-plan:`)**와 **실제 실행 기록(`prov:`)**을 한 번에 읽는 미니 예시다.

```turtle
@prefix p-plan: <http://purl.org/net/p-plan#> .
@prefix prov:   <http://www.w3.org/ns/prov#> .
@prefix ex:     <https://example.org/workflow#> .

# ── 1) 설계 층 (P-Plan): 워크플로우 뼈대 ──────────────────────────────
ex:PricingReportPlan a p-plan:Plan .

ex:RawPriceVar a p-plan:Variable ;
    p-plan:isVariableOfPlan ex:PricingReportPlan .

ex:ReportVar a p-plan:Variable ;
    p-plan:isVariableOfPlan ex:PricingReportPlan .

ex:CollectStep a p-plan:Step ;
    p-plan:isStepOfPlan ex:PricingReportPlan ;
    p-plan:hasOutputVar ex:RawPriceVar .

ex:DraftReportStep a p-plan:Step ;
    p-plan:isStepOfPlan ex:PricingReportPlan ;
    p-plan:isPrecededBy ex:CollectStep ;           # 수집 단계가 선행됨
    p-plan:hasInputVar  ex:RawPriceVar ;           # 입력 슬롯
    p-plan:hasOutputVar ex:ReportVar .             # 출력 슬롯

# ── 2) 실행 층 (PROV-O) + 설계 연결 (P-Plan) ─────────────────────────
ex:run-draft-01 a prov:Activity , p-plan:Activity ;
    p-plan:correspondsToStep ex:DraftReportStep ;  # 어떤 설계 단계의 실행인가
    prov:used                ex:raw-price-a-dec .  # 실제 사용한 원자료

ex:report-v1 a prov:Entity , p-plan:Entity ;
    p-plan:correspondsToVariable ex:ReportVar ;    # 어떤 출력 슬롯의 결과물인가
    prov:wasGeneratedBy          ex:run-draft-01 ; # 어느 실행에서 생성됐나
    prov:wasDerivedFrom          ex:raw-price-a-dec .
```

---

## 3. 왜 AI·에이전틱 워크플로우 실무에서 유용한가

`PROV-O`만 쓰면 "12월 10일에 실행 A가 보고서 v1을 만들었다"는 **과거 사실**은 기록할 수 있지만, 다음 질문에는 답하기 어렵다.
- *"어제 돌린 실행과 오늘 돌린 실행이 **같은 워크플로우의 같은 단계**를 돌린 것인가?"*
- *"원자료에 오류가 발견되었을 때, **어느 설계 단계(`Step`)부터 다시 실행**해야 하고 그 뒤에 매달린 승인 단계는 무엇인가?"*

`P-Plan`으로 **설계도(`Plan`·`Step`·`Variable`)**를 분리하고 `correspondsToStep`·`correspondsToVariable`로 연결해 두면,
1. **재실행 범위 계산**: 오염된 산출물(`prov:Entity`)에서 `prov:wasDerivedFrom+`로 영향 산출물을 찾고, `p-plan:correspondsToStep`과 `p-plan:isPrecededBy*`를 따라 **재실행해야 할 단계와 후속 승인 단계**를 정확히 뽑아낼 수 있다.
2. **누락 검증(SHACL)**: "모든 실행 기록은 반드시 설계된 `p-plan:Step`에 연결되어야 한다"처럼 설계와 실행의 단절을 배포 전에 차단할 수 있다.

---

## 4. 먼저 예측해보기 (Predict)
> A사 원자료(`ex:raw-price-a-dec`)에 오타가 발견되었다.
> 이 원자료에서 파생된 산출물들을 만든 실제 실행(`?run`)을 찾아낸 뒤, **워크플로우 설계도상 어느 단계(`?step`)를 다시 돌려야 하는지** 조회하려 한다.
>
> **질문**: `prov:wasDerivedFrom+`로 오염된 산출물(`?artifact`)을 찾았다면, 이어서 어떤 `PROV-O`·`P-Plan` 속성 두 개를 연결해야 재실행할 설계 단계(`?step`)에 도달할 수 있을까?

**확인 및 해설**

- **정답**: 오염된 산출물에서 **`prov:wasGeneratedBy`**로 실제 실행(`?run`)을 찾고, 그 실행에서 **`p-plan:correspondsToStep`**을 따라가면 설계 단계(`?step`)에 도달한다.
- **SPARQL로 확인하는 모습**:
  ```sparql
  PREFIX prov:   <http://www.w3.org/ns/prov#>
  PREFIX p-plan: <http://purl.org/net/p-plan#>

  SELECT DISTINCT ?step WHERE {
    ?artifact prov:wasDerivedFrom+ ex:raw-price-a-dec ;
              prov:wasGeneratedBy  ?run .
    ?run      p-plan:correspondsToStep ?step .
  }
  ```

> [!note] 실무 적용 시 주의할 점 2가지
> 1. **`p-plan:isPrecededBy`는 기본 정의상 전이 속성(`owl:TransitiveProperty`)이 아니다.** 여러 단계를 건너뛰어 선후 관계를 찾으려면 SPARQL 경로 연산자(`p-plan:isPrecededBy+` 또는 `*`)를 쓰거나, 팀의 로컬 TBox/RBox에 별도 규칙을 명시해야 한다.
> 2. **비공식 커뮤니티 어휘이므로 프로파일을 명시하자.** `P-Plan` 전체를 무작정 `owl:imports`하기보다, 팀에서 실제로 사용하는 핵심 클래스·속성 목록을 TBox 문서에 선언해 두고 `SHACL`로 검증하는 편이 안전하다.

---

> **실전 예제에서 바로 확인하기**: [실습 예제 2. 에이전틱 워크플로우와 PROV-O 오류 전파](../02-examples/02-agentic-workflow/README.md) — `P-Plan` + `PROV-O` + `SHACL`로 3단 워크플로우와 오류 전파·총 리스크를 직접 계산하는 전체 TTL·쿼리 4종 세트를 확인할 수 있다.
