# 4. 신뢰 보정 KPI 해석 예제 (`04-trust-calibration-kpi/`)

> **상위 안내:** [실습 예제 안내](../README.md) · **이전 예제:** [3. 에이전트 작업 기억](../03-agent-memory/README.md) · **관련 본문:** [V8. PROV-O 표준 어휘](../../03-standard-vocabularies/08-PROV-O-출처와_이력_관리.md)

AI에게 일을 맡길 때 사람의 신뢰가 AI의 실제 역량에 맞는지 재는 지표가 있습니다. **RAIR**는 AI가 맞을 때 제대로 따랐는지, **RSR**은 AI가 틀릴 때 자기 판단을 지켰는지를 봅니다. 그런데 운영 화면에 매일 뜨는 것은 이 지표가 아니라 **수용률** 같은 로그 수치입니다.

수용률 80%는 "사용자가 AI에 과잉 의존한다"로도, "AI가 잘해서 받아들인다"로도 읽힙니다. 데이터만으로는 둘을 가를 수 없으므로 결국 사람이 해석합니다. 이 예제는 그 **해석을 근거·판단자·시점과 함께 개체로 남기고**, 나중에 정답이 들어왔을 때 해석이 맞았는지 묻는 방법을 보여 줍니다.

- [3. 에이전트 작업 기억 예제](../03-agent-memory/README.md)는 워크플로우에서 생긴 결정·실패·조치·회고를 개체로 쌓고 SPARQL로 물었습니다.
- 이 예제는 같은 방식을 **KPI 해석 과정**에 적용합니다. 관측, 해석 판단, 상태 추정, 정책, 개입, 결과를 개체로 쌓습니다.

> [!NOTE]
> 모든 수치는 **가상 데이터**입니다. 지표와 결과는 방법을 보여 주는 예시이고, 실제로는 각자의 업무 데이터에 대입해 맞는 지표를 다시 모델링해야 합니다([05 문서 7절](docs/05-행동지표_분석.md#7-실제-데이터에-적용할-때)). P2 기간 값(RAIR 36/40, RSR 24/30)은 「신뢰 보정과 신뢰 가능한 위임」 글의 가상 예시와 같습니다. 접두사 `tc:`는 이 예제를 위한 예시 어휘입니다.

---

## 1. 핵심 아이디어: 온톨로지는 해석할 수 있도록 맥락을 고정한다

"수용률 80%"라는 숫자만으로는 아무것도 해석할 수 없습니다. 무엇을 셌는지, 어느 기간·어느 정의 버전인지, 누가 어떻게 읽었는지가 함께 있어야 합니다. 이 예제의 그래프는 그 맥락을 숫자에 붙여 둡니다.

| 숫자 옆에 붙는 맥락 | 이 예제의 개체·속성 |
|---|---|
| 무엇을 셌나 | `tc:MetricDefinition` → `tc:OperandBinding` → `tc:ObservableProperty`(H·A·F·Y) |
| 어느 기간, 어느 출처 | `tc:ObservationSet`(P1·P2·P3) → `tc:DataSource` |
| 어떤 정의 버전 | `tc:definition` → `tc:rair_v1_0` / `tc:rair_v1_1` |
| 계산이 성립하나 | `tc:Constraint` + SHACL (분모 0, 최초 판단 누락) |
| 누가 언제 무엇을 근거로 읽었나 | `tc:InterpretationJudgment` + `prov:wasAttributedTo` · `prov:generatedAtTime` · `tc:rationale` |
| 그 해석이 맞았나 | `tc:checkedAgainst` → `tc:MetricResult`, `tc:status` |
| 숫자를 어디서 어떻게 가져왔나 | `prov:wasGeneratedBy` → `tc:QueryRun` → `prov:used` → `tc:EventDefinition` (분석 도구 이벤트 정의 버전) |

---

## 2. 해설 문서 (`docs/` — 순서대로 읽기)

| 순서 | 문서 | 다루는 내용 |
|---|---|---|
| **0** | [00-KPI_해설.md](docs/00-KPI_해설.md) | **먼저 읽기:** 에피소드 기록(H·A·F), 네 칸 표, 수용률·RAIR·RSR을 P2 데이터로 계산하고 같은 수용률 80%가 정반대 상황일 수 있음을 비교 |
| **1** | [01-root와_leaf_온톨로지_구조.md](docs/01-root와_leaf_온톨로지_구조.md) | root(지표 정의)와 leaf(수용률)의 차이, TBox 두 층, 판단을 관계가 아닌 개체로 두는 이유 |
| **2** | [02-제약과_재계산.md](docs/02-제약과_재계산.md) | SHACL 품질 게이트(정상 PASS, 위반 예시 6개 적발), 에피소드에서 RAIR v1.0·v1.1·RSR 재계산과 저장값 대조 |
| **3** | [03-판단_추적과_갱신.md](docs/03-판단_추적과_갱신.md) | SPARQL 4종: 미확인 판단, 개입의 출발 해석 역추적, 정의 버전 변경 뒤 유효성, 해석 규칙 승격 후보, 델타 |
| **4** | [04-분석도구_연동.md](docs/04-분석도구_연동.md) | 제품 분석 도구(예: Mixpanel·Amplitude)에서 API로 leaf를 가져올 때 이벤트 정의·조회 실행을 남기는 법, 이벤트 정의 변경 영향 질의 |
| **5** | [05-행동지표_분석.md](docs/05-행동지표_분석.md) | 누가 맞고 누가 틀렸나(네 가지 상황), 행동 지표를 알 수 있는 시점별로 정의하고, AI 실패와 과잉 의존을 따로 나눠 가장 연관된 지표를 통계·머신러닝으로 순위 매기기, 가설·정의는 사람이 정하는 영역 |

---

## 3. 실습 파일 구성

| 폴더 | 파일 | 역할 |
|---|---|---|
| `ontology/` | [tc-tbox.ttl](ontology/tc-tbox.ttl) | **TBox·RBox:** root 층(지표 정의·바인딩·계산 규칙·제약·관측 묶음·`MetricResult`), 폐루프 층(`ProxyMetric` → `InterpretationJudgment` → `StateEstimate` → `CalibrationPolicy` → `Intervention` → `Outcome`), 전이 관계 `tc:basedOn` |
| `data/` | [metrics.ttl](data/metrics.ttl) | **ABox (root):** RAIR·RSR·수용률 정의, RAIR v1.1 개정(조언 전 잠금 조건), 제약 2종, 기간 P1~P3, 저장된 `MetricResult` 8개 |
| `data/` | [episodes.ttl](data/episodes.ttl) | **ABox (관측):** 에피소드 325건 (H·A·F 정오와 수용 여부). [generate_episodes.py](scripts/generate_episodes.py)로 생성 |
| `data/` | [judgments.ttl](data/judgments.ttl) | **ABox (해석):** leaf 관측 3개, 해석 판단 4개, 폐루프 두 갈래 |
| `data/` | [analytics-catalog.ttl](data/analytics-catalog.ttl) | **ABox (수집):** 분석 도구(예시), 수용 이벤트 정의 v3·v4 |
| `data/` | [analytics-responses/](data/analytics-responses/) | 조회 API 응답을 흉내 낸 가상 JSON 4개 |
| `data/` | [analytics-runs.ttl](data/analytics-runs.ttl) | **ABox (수집, 생성 파일):** `QueryRun` 4개와 leaf 출처. [ingest_analytics.py](scripts/ingest_analytics.py)로 생성 |
| `data/` | [behavior-indicators.ttl](data/behavior-indicators.ttl) | **ABox (행동 지표):** AI 실패 신호 후보 6개와 이벤트 규칙 |
| `data/` | [behavior-events.csv](data/behavior-events.csv) | 에피소드별 행동 기록(가상, 표). [generate_behavior.py](scripts/generate_behavior.py)로 생성 |
| `data/` | [indicator-assessment.ttl](data/indicator-assessment.ttl) | 지표 평가 결과(생성 파일). [rank_indicators.py](scripts/rank_indicators.py)로 생성 |
| `data/` | [bad-examples.ttl](data/bad-examples.ttl) | 일부러 규칙을 어긴 예시 6개 (SHACL이 잡는지 확인용, 정상 데이터에는 미포함) |
| `shapes/` | [tc-shapes.ttl](shapes/tc-shapes.ttl) | **SHACL:** 판단 필수 정보, 확인한 판단의 사후 결과 연결, `MetricResult` 값/미정의 택일, 분모 0·최초 판단 누락 금지, 규칙 승격 조건 |
| `queries/` | [01-지표_재계산.rq](queries/01-지표_재계산.rq) | 기간별 RAIR·RSR·수용률 분자·분모와 H 누락 수 |
| `queries/` | [02-미확인_판단_탐지.rq](queries/02-미확인_판단_탐지.rq) | 사후 결과가 나왔는데 아직 `Open`인 판단 |
| `queries/` | [03-개입_출발_해석_역추적.rq](queries/03-개입_출발_해석_역추적.rq) | `tc:basedOn+`로 개입 결과에서 출발 해석과 leaf 관측까지 역추적 |
| `queries/` | [04-정의버전_유효성_점검.rq](queries/04-정의버전_유효성_점검.rq) | 정의 v1.1에서 무효화·재검증된 결과와 거기 기댄 판단 |
| `queries/` | [05-해석규칙_승격_후보.rq](queries/05-해석규칙_승격_후보.rq) | 여러 기간에서 지지된 가설 (무효 결과 제외 집계 포함) |
| `queries/` | [06-이벤트정의_변경_영향.rq](queries/06-이벤트정의_변경_영향.rq) | 새 이벤트 정의가 적용된 기간을 옛 정의로 조회한 leaf와 거기 기댄 판단 |
| `scripts/` | [analyze_trust_kpi.py](scripts/analyze_trust_kpi.py) | **통합 분석:** `pyshacl` 검증(rdflib) + `pyoxigraph` 저장소에서 SPARQL 6종 + 저장값 대조 + 델타 |

---

### 직접 실행해보기

```bash
pip install rdflib pyshacl pyoxigraph
python3 notes/02-examples/04-trust-calibration-kpi/scripts/generate_episodes.py   # 선택: 에피소드 재생성
python3 notes/02-examples/04-trust-calibration-kpi/scripts/ingest_analytics.py    # 선택: API 응답 → analytics-runs.ttl
python3 notes/02-examples/04-trust-calibration-kpi/scripts/analyze_trust_kpi.py

# 행동 지표 분석 (05 문서)
pip install numpy scipy scikit-learn
python3 notes/02-examples/04-trust-calibration-kpi/scripts/generate_behavior.py    # 선택: 행동 기록 재생성
python3 notes/02-examples/04-trust-calibration-kpi/scripts/rank_indicators.py
```

SHACL 검증에는 `rdflib` 그래프가 필요해서 `rdflib`로 읽고, 반복 조회는 같은 TTL에서 만든 `pyoxigraph` 저장소에서 실행합니다.
