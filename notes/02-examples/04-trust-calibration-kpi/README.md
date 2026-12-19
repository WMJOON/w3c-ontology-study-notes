# 4. Working Memory 기반 워크플로 최적화 예제 (`04-trust-calibration-kpi/`)

> **상위 안내:** [실습 예제 안내](../README.md) · **이전 예제:** [3. 에이전트 작업 기억](../03-agent-memory/README.md) · **관련 본문:** [V8. PROV-O 표준 어휘](../../03-standard-vocabularies/08-PROV-O-출처와_이력_관리.md)

에이전트 워크플로가 실패하면 모델을 탓하기 쉽습니다. 하지만 실패는 대개 특정 업무·단계·맥락·자원이 겹친 곳에서 납니다. 이 예제는 실행 이력을 남기고, 조합별 실패 확률을 추정하고, 실패가 어디서 생겨 어떻게 퍼지는지 그래프로 따라가고, 개선안을 사람이 승인한 뒤 같은 조건에서 효과를 비교합니다.

- [3. 에이전트 작업 기억 예제](../03-agent-memory/README.md)는 결정·실패·조치·회고를 개체로 쌓았습니다. 이 예제는 그 어휘(`wm:UserDecision`, `wm:IssueNote`, Episode → Pattern → Principle)를 **워크플로 실행 이력**에 붙입니다.
- 이 폴더의 이전 판(신뢰 보정 KPI 해석)은 [`docs/trust-calibration/`](docs/trust-calibration/00-KPI_해설.md)으로 옮겼고, 데이터·스크립트는 그대로 동작합니다. 신뢰 보정은 이제 [04 문서](docs/04-인간개입과_신뢰보정.md)에서 인간 개입의 일부로 다룹니다.

> [!NOTE]
> 실행 로그 720건은 시드를 고정한 **가상 데이터**입니다. 생성 조건은 [01 문서](docs/01-실행이력_온톨로지.md#14-가상-데이터-생성-조건)에 공개했고, 분석은 심어 둔 구조를 되찾는지 확인하는 용도입니다. model_A·B·C는 가상 이름입니다. 실제로 쓸 때는 각자의 실행 로그에 대입해 지표를 다시 모델링해야 합니다. 폴더 이름은 외부 링크가 깨지지 않도록 그대로 두었습니다. 접두사 `tc:`·`wf:`는 이 예제를 위한 예시 어휘입니다.

---

## 1. 이 예제가 답하는 질문

| 질문 | 근거와 답 (가상 데이터 기준) | 문서 |
|---|---|---|
| 1. 어떤 조건에서 성공률이 낮아지나 | 맥락 누락(missing_fields) + gather 단계. v1(누락 게이트 도입 전)에서 세 업무 모두 gather 원천 실패 사후 평균 39~44%. 회귀에서도 맥락 누락이 가장 큰 위험 요인(+2.27) | [02](docs/02-조건부_실패확률_분석.md) |
| 2. 어떤 자원이 어느 단계에 맞나 | 표·코드 검증은 규칙 엔진이 LLM 자체 검증보다 첫 검증 재현율이 높음(표 추출 v1 → v2). 표 추출의 extract 원천 실패는 v1(model_A) 11/109에서 v2(model_B) 0/89로 줄었지만, v2에서 규칙 검증·국소 재시작도 함께 바뀌어 이 로그로는 model_B 단독 효과를 가를 수 없음. 확정에는 자원만 바꾼 동시 실험이 필요. 요약 검증은 규칙화가 안 돼 LLM 유지 | [02](docs/02-조건부_실패확률_분석.md), [05](docs/05-워크플로_개선과_효과검증.md) |
| 3. 실패는 어디서 비롯돼 어떻게 퍼지나 | 평가된 실패의 대부분이 경보 없이 전달됨(v1 53건 중 44건). gather 결함이 데이터 의존을 따라 하류 4단계까지 닿음. 재작업은 verify → gather가 최다(72회) | [03](docs/03-실행그래프_분석.md) |
| 4. 인간 개입은 언제 유효한가 | 경보가 난 실행끼리 비교할 때, v1에서는 사람 검토가 나은 쪽으로 보였지만(17/17 대 30/39, 95% 구간 겹침), v2에서는 시스템 재실행만으로 26/26(사람 검토는 3건뿐). 사람의 가치가 시스템 역량에 따라 달라질 수 있음을 시사하나, 시기·자원이 달라 확정은 실험으로. RAIR는 최초 판단(H)이 없어 계산 불가로 남김 | [04](docs/04-인간개입과_신뢰보정.md) |
| 5. 어떤 변경이 성과를 개선했나 | 맥락 구성을 맞춘 비교에서 표 추출 +18.3%p, 코드 수정 +11.2%p(P(v2>v1)≈1.00), 검증 방식을 바꾸지 않은 요약은 차이 없음. 관측 비교이므로 확정은 동시 실험으로 | [05](docs/05-워크플로_개선과_효과검증.md) |
| 6. 개선을 이후 실행·정책에 어떻게 반영하나 | 제안 → 사용자 승인(`wm:UserDecision`) → 정책 개정(되돌릴 버전 포함) → 새 버전 KPI로 재평가. 회고는 Episode → Pattern → Principle로 승격해 `wm:guardsStep`으로 단계에 붙임 | [05](docs/05-워크플로_개선과_효과검증.md), [06](docs/06-MSO_연동.md) |

---

## 2. 해설 문서 (`docs/` — 순서대로 읽기)

| 순서 | 문서 | 다루는 내용 |
|---|---|---|
| **0** | [00-워크플로_최적화_개요.md](docs/00-워크플로_최적화_개요.md) | 질문, 설계 원칙 6가지, 전체 흐름, 이전 판과의 관계와 경로 대응표 |
| **1** | [01-실행이력_온톨로지.md](docs/01-실행이력_온톨로지.md) | 분석 단위(실행·턴·단계 실행·버전), 관계를 뜻별로 나누기, 로그 필드, 가상 데이터 생성 조건, SHACL |
| **2** | [02-조건부_실패확률_분석.md](docs/02-조건부_실패확률_분석.md) | 평가 완료 분모와 커버리지, Beta-Binomial 신용구간, 결정 시점 변수만 쓴 상호작용 분석 |
| **3** | [03-실행그래프_분석.md](docs/03-실행그래프_분석.md) | 상태 전이, 재작업 루프, 최초 오류 vs 발견 위치, 병목, 복구 경로, SPARQL 경로 질의 |
| **4** | [04-인간개입과_신뢰보정.md](docs/04-인간개입과_신뢰보정.md) | 개입의 선택 편향, 경보 건끼리 비교, RAIR·RSR을 쓸 수 있는 조건, 신뢰 보정 문서 안내 |
| **5** | [05-워크플로_개선과_효과검증.md](docs/05-워크플로_개선과_효과검증.md) | KPI 12종, 개선 제안의 필수 항목, 승인과 정책 개정, 같은 조건 비교, 회고에서 원칙으로 |
| **6** | [06-MSO_연동.md](docs/06-MSO_연동.md) | MSO 스킬 역할 분담, 최적화 루프, 읽기 전용 경계, 남은 일 |
| 부록 | [trust-calibration/](docs/trust-calibration/00-KPI_해설.md) | 이전 판: 신뢰 보정 KPI 해석 (00~05) |

---

## 3. 실습 파일 구성

### 워크플로 최적화

| 폴더 | 파일 | 역할 |
|---|---|---|
| `ontology/` | [workflow-tbox.ttl](ontology/workflow-tbox.ttl) | **TBox·RBox:** 워크플로 정의·버전·실행·턴·단계 실행·자원·산출물·평가·실패·복구·제안·정책 개정. `p-plan`·`prov`·`wm:` 재사용 |
| `data/` | [runs/execution-log.jsonl](data/runs/execution-log.jsonl) | 원시 실행 로그 (MSO auditlog 봉투). [generate_runs.py](scripts/generate_runs.py)로 생성 |
| `data/` | [runs/ground-truth.json](data/runs/ground-truth.json) | 생성기가 심은 정답. **테스트만** 읽음 |
| `data/` | [workflow-definition.ttl](data/workflow-definition.ttl) | 워크플로 정의·단계·버전 v1/v2·업무 유형·맥락·자원 |
| `data/` | [workflow-metrics.ttl](data/workflow-metrics.ttl) | KPI 정의 14개 (12종, 단계 성공률은 단계별), 분모 기준과 계산 조건 |
| `data/` | [workflow-kpis.ttl](data/workflow-kpis.ttl) | KPI 결과 112개와 로그 SHA-256 (생성 파일) |
| `data/` | [workflow-traces.ttl](data/workflow-traces.ttl) | 표본 실행 20건의 전체 그래프 (생성 파일) |
| `data/` | [workflow-optimization.ttl](data/workflow-optimization.ttl) | 개선 제안 5건, 사용자 승인, 정책 개정, 회고·패턴·원칙 |
| `data/` | [workflow-bad-examples.ttl](data/workflow-bad-examples.ttl) | 일부러 규칙을 어긴 예시 6건 |
| `shapes/` | [workflow-shapes.ttl](shapes/workflow-shapes.ttl) | **SHACL:** 실행 필수 정보, 분모 규칙, 독립 평가 조건, 제안 필수 항목, 승인·되돌림·승인 범위 |
| `queries/` | [07](queries/07-실패_최초오류_역추적.rq) · [08](queries/08-재작업_루프_탐지.rq) · [09](queries/09-산출물_하류_영향.rq) · [10](queries/10-정책개정_근거_역추적.rq) · [11](queries/11-계산조건_점검.rq) | 최초 오류 역추적, 재작업 루프, 하류 영향, 개정 근거 역추적, 계산 조건 점검 |
| `scripts/` | [build_workflow_graph.py](scripts/build_workflow_graph.py) | 로그 → KPI 결과·표본 그래프 |
| `scripts/` | [check_workflow_graph.py](scripts/check_workflow_graph.py) | SHACL(정상·비정상) + KPI 재계산 대조 + SPARQL 07~11 (`pyoxigraph`) |
| `scripts/` | [analyze_workflow.py](scripts/analyze_workflow.py) | 기술통계 · 베이즈 추정 · 상호작용 · 그래프 · 개입 · 전후 비교 |
| `tests/` | [test_workflow_example.py](tests/test_workflow_example.py) | 회귀 테스트 14개 |

### 신뢰 보정 KPI (이전 판, 그대로 유지)

`ontology/tc-tbox.ttl`, `data/metrics.ttl`·`episodes.ttl`·`judgments.ttl`·`analytics-*`·`behavior-*`·`indicator-assessment.ttl`·`bad-examples.ttl`, `shapes/tc-shapes.ttl`, `queries/01~06`, `scripts/analyze_trust_kpi.py`·`generate_episodes.py`·`ingest_analytics.py`·`generate_behavior.py`·`rank_indicators.py`. 설명은 [trust-calibration/](docs/trust-calibration/00-KPI_해설.md) 문서에 있습니다.

---

### 직접 실행해보기

의존성: Python 3.10+, `rdflib`, `pyshacl`, `pyoxigraph`, `numpy`, `scipy`, `scikit-learn`. 외부 모델이나 서버는 필요 없습니다.

```bash
pip install rdflib pyshacl pyoxigraph numpy scipy scikit-learn
cd notes/02-examples/04-trust-calibration-kpi

# 워크플로 최적화
python3 scripts/generate_runs.py          # 선택: 로그 재생성 (시드 고정, 같은 결과)
python3 scripts/build_workflow_graph.py   # 로그 → KPI 결과·표본 그래프
python3 scripts/check_workflow_graph.py   # SHACL · KPI 대조 · SPARQL 07~11
python3 scripts/analyze_workflow.py       # 통계·그래프 분석
python3 -m unittest discover -s tests     # 회귀 테스트

# 신뢰 보정 KPI (이전 판)
python3 scripts/analyze_trust_kpi.py
python3 scripts/rank_indicators.py
```

SHACL 검증과 추론 입력에는 `rdflib` 그래프가 필요해서 `rdflib`로 읽고, 반복 조회는 같은 TTL에서 만든 `pyoxigraph` 저장소에서 실행합니다.
