# 1. Root와 leaf: 신뢰 보정 KPI의 온톨로지 구조

> **목차:** [신뢰 보정 KPI 해석 예제 안내](../../README.md) · **이전:** [0. KPI 해설](00-KPI_해설.md) · **다음:** [2. 제약과 재계산](02-제약과_재계산.md)

## 1.1 배경: 지표는 정해져 있는데 화면에는 다른 숫자가 뜬다

신뢰 보정 지표 RAIR와 RSR은 에피소드마다 세 값을 기록해야 계산됩니다. 값은 모두 1(정답) 또는 0(오답)입니다.

| 기호 | 뜻 |
|---|---|
| **H** | 사람이 AI 조언을 보기 **전에** 내린 최초 판단의 정오 |
| **A** | AI 판단의 정오 |
| **F** | AI 조언을 본 **뒤** 사람이 내린 최종 판단의 정오 |
| **Y** | 정오를 판정하는 기준 (정답 라벨 또는 루브릭) |

두 지표의 정의는 다음과 같습니다. 각 지표를 처음 보신다면 [0. KPI 해설](00-KPI_해설.md)을 먼저 읽어 주세요.

$$
\mathrm{RAIR} = \frac{N(H=0,\ A=1,\ F=1)}{N(H=0,\ A=1)}
$$

$$
\mathrm{RSR} = \frac{N(H=1,\ A=0,\ F=1)}{N(H=1,\ A=0)}
$$

- RAIR: 사람이 처음에 틀리고 AI가 맞았던 경우 가운데, AI를 따라 정답에 이른 비율입니다.
- RSR: 사람이 처음에 맞고 AI가 틀렸던 경우 가운데, 자기 판단을 지킨 비율입니다.

문제는 실서비스 로그에는 대개 **H가 없다**는 것입니다. 사람이 AI 조언을 보기 전에 무엇을 생각했는지는 기록되지 않습니다. 그래서 운영에서는 수용률(AI 제안을 받아들인 비율) 같은 **leaf 신호**를 보고 RAIR·RSR 같은 **root 개념**을 짐작합니다.

| 구분 | 예 | 계산 조건 | 무엇을 말하나 |
|---|---|---|---|
| root | RAIR, RSR | H·A·F와 정답 Y가 모두 필요 | 의존이 **적절했는가** |
| leaf | 수용률 | 로그만 있으면 됨 | 사용자가 **무엇을 했는가** |

이 예제의 세 기간은 이 간극을 그대로 보여 줍니다(모두 가상).

| 기간 | 출처 | 에피소드 | 수용률 | H 기록 |
|---|---|---|---|---|
| P1 (2026-10) | 실서비스 수용 로그 | 50 | 80% | 없음 |
| P2 (2026-11) | 최초 판단 기록 실험 도구 | 140 | 80% | 있음 |
| P3 (2026-12) | 최초 판단 기록 실험 도구 | 135 | 80% | 있음 |

세 기간 모두 수용률은 80%입니다. 같은 숫자를 어떻게 읽었는지가 이 예제의 주제입니다.

---

## 1.2 두 층으로 나눠 보는 TBox

[`ontology/tc-tbox.ttl`](../../ontology/tc-tbox.ttl)은 두 층으로 이뤄져 있습니다.

### ① Root 층: 지표를 정의로 고정한다

> **답하는 질문:** 이 숫자는 어떤 정의의 몇 번째 버전으로, 어떤 관측을 어떻게 세어 나왔는가?

```mermaid
flowchart LR
    MD["MetricDefinition<br/>rair_v1_0"] -->|hasOperand| OB["OperandBinding<br/>분자: H=0,A=1,F=1<br/>분모: H=0,A=1"]
    OB -->|boundTo| OP["ObservableProperty<br/>H · A · F · Y"]
    MD -->|hasRule| CR["CalculationRule<br/>분자 ÷ 분모"]
    CR -->|hasConstraint| C["Constraint<br/>분모 0 · H 누락"]
    EP["Episode<br/>(sosa:Observation)"] -->|inSet| OS["ObservationSet<br/>P1 · P2 · P3"]
    OS -->|fromSource| DS["DataSource"]
    MR["MetricResult"] -->|definition| MD
    MR -->|fromSet| OS
```

- `MetricDefinition`은 버전마다 개체 하나입니다. `rair_v1_1`은 `tc:nextVersionOf tc:rair_v1_0`으로 이어집니다.
- `MetricResult`는 **어떤 정의 버전**과 **어떤 관측 묶음**에서 나왔는지를 반드시 가집니다. 둘 중 하나라도 다르면 다른 결과입니다.
- `Episode`와 `ObservableProperty`는 W3C 관측 어휘 SOSA의 하위 클래스로 두었습니다.

### ② 해석 층: leaf에서 root로 가는 길을 판단으로 남긴다

> **답하는 질문:** 이 수용률을 누가, 언제, 무엇을 근거로 어떻게 읽었고, 그 해석이 어떤 개입으로 이어졌는가?

```mermaid
flowchart LR
    classDef judge fill:#FDEBD0,stroke:#C0392B,stroke-width:2px
    PM["ProxyMetric<br/>수용률 80%"] --> IJ["InterpretationJudgment<br/>근거 · 판단자 · 시점"]:::judge
    IJ --> SE["StateEstimate"] --> CP["CalibrationPolicy"] --> IV["Intervention"] --> OC["Outcome"]
    IJ -.->|checkedAgainst| MR["MetricResult<br/>(사후 정답)"]
```

화살표 방향은 데이터의 `tc:basedOn`과 반대입니다. 데이터에서는 아래 노드가 위 노드를 가리킵니다(`estimate_01 tc:basedOn judgment_01`). `tc:basedOn`은 `owl:TransitiveProperty`이고 `prov:wasDerivedFrom`의 하위 속성입니다. 그래서 `Outcome`에서 `tc:basedOn+` 한 줄로 출발 관측까지 거슬러 올라갈 수 있습니다. 03번 예제의 `wm:causedBy`와 같은 구조입니다.

---

## 1.3 왜 판단을 관계가 아니라 개체로 두는가

가장 단순한 모델은 `metric_obs_01 tc:indicates tc:OverReliance` 같은 관계 한 줄입니다. 하지만 해석에는 다음이 따라붙습니다.

| 해석에 붙는 정보 | 관계 한 줄로 | 개체로 |
|---|---|---|
| 누가 판단했나 | 붙이기 어려움 | `prov:wasAttributedTo tc:reviewer_A` |
| 언제 판단했나 | 붙이기 어려움 | `prov:generatedAtTime` |
| 무엇을 근거로 | 붙이기 어려움 | `tc:rationale` |
| 지금도 유효한가 | 지우거나 덮어써야 함 | `tc:status`, `tc:revises` |
| 두 사람의 해석이 다르면 | 충돌 | 두 개체를 나란히 보관 |

그래서 [`data/judgments.ttl`](../../data/judgments.ttl)의 판단은 모두 개체입니다.

```turtle
tc:judgment_02 a tc:InterpretationJudgment ;
    rdfs:label "P2 수용률 80% → AI가 잘해서 수용"@ko ;
    tc:basedOn tc:metric_obs_02 ;
    tc:revises tc:judgment_01 ;                      # 이전 판단을 지우지 않고 갱신
    tc:hypothesis tc:CompetentAIHypothesis ;
    tc:concludes tc:estimate_02 ;
    tc:rationale "RSR 80%: AI 오답 구간에서도 80%가 최초 판단을 지킴. 과잉 의존 해석을 약화." ;
    prov:wasAttributedTo tc:reviewer_A ;
    prov:generatedAtTime "2026-12-02T10:00:00+09:00"^^xsd:dateTime ;
    tc:status tc:Supported ;
    tc:checkedAgainst tc:result_rair_P2 , tc:result_rsr_P2 .
```

이 예제에 들어 있는 판단 네 개는 다음과 같습니다.

| 판단 | 대상 | 가설 | 판단자 | 상태 | 확인에 쓴 결과 |
|---|---|---|---|---|---|
| `judgment_01` | P1 수용률 80% | 과잉 의존 | A | Weakened | RSR P2 |
| `judgment_02` | P2 수용률 80% | AI가 잘해서 | A | Supported | RAIR P2, RSR P2 |
| `judgment_03` | P3 수용률 80% | AI가 잘해서 | B | **Open** | 없음 |
| `judgment_04` | P3 수용률 80% | AI가 잘해서 | C | Supported | RAIR P3 |

수용률은 세 기간 모두 80%로 같습니다. 그런데 해석은 과잉 의존에서 "AI가 잘해서"로 바뀌었습니다. 그 이유는 판단 개체의 근거와 `checkedAgainst`에 남아 있습니다. 다음 문서에서는 이 판단들이 기대는 숫자가 제대로 계산됐는지부터 확인합니다.
