# 2. 에이전틱 워크플로우와 PROV-O 오류 전파 (`02-agentic-workflow/`)

> **상위 안내:** [실습 예제 안내](../README.md) · **관련 본문:** [3장. 공통 의미와 개별 사실](../../01-concepts/03-0-공통_의미와_개별_사실.md) · [4장. 관계형 추론의 동작](../../01-concepts/04-0-관계형_추론의_동작.md) · [6장b. 조사 출처와 이력 관리](../../01-concepts/06-2-조사_출처와_이력_관리하기.md) · [V8. PROV-O 표준 어휘](../../03-standard-vocabularies/08-PROV-O-출처와_이력_관리.md) · [C1. P-Plan 커뮤니티 확장 어휘](../../04-community-vocabularies/01-P-Plan-워크플로우와_계획_표현.md)

AI 에이전트와 사람이 함께 산출물을 만들고 검증하는 **에이전틱 워크플로우**(Agentic Workflow)를 **`P-Plan`(설계 층) + W3C `PROV-O`(실행·출처 층)** 중심으로 설계·검증하는 실습 예제입니다. [**Multi-Swarm Orchestrator (MSO)**](https://github.com/WMJOON/multi-swarm-orchestrator) 스킬셋의 세 핵심 계층(작업 흐름 · 산출물 공급망 · 작업 기억) 가운데 **작업 흐름**(Workflow)과 **산출물 공급망(Artifact Stream)** 두 가지만 학습용으로 축약해 옮겼습니다.

기존 [시장조사 예제](../01-market-research/)가 외부 사실을 기록하는 **OWA(열린 세계)** 예제라면, 이 예제는 워크플로우의 누락을 검증하고 산출물 간 **오류 전파(Error Propagation)와 총 리스크**를 계산하는 **CWA(닫힌 세계) + Provenance** 예제입니다.

Agentic Workflow를 포함한 AI System 전반에서는 **평가(Evaluation)와 최적화(Optimization)가 반복(Loop)해서 발생한다**고 생각합니다. 또한 앞단 **산출물의 의미 편향(Semantic Bias)이 후속 단계의 판단 편향(Decision Bias)을 야기한다**고 보기 때문에, **출처에 대한 검증과 산출물의 신뢰도 추적**이 무엇보다 중요합니다. 이 예제는 그러한 견해를 온톨로지로 기술해 보았고, 실제 운영([MSO](https://github.com/WMJOON/multi-swarm-orchestrator))에도 적용해 보고 있는 구조를 정리한 것입니다.

---

## 1. 해설 문서 (`docs/`)

| 순서 | 문서 | 다루는 내용 |
|---|---|---|
| **1** | [01-워크플로우와_산출물_흐름.md](docs/01-워크플로우와_산출물_흐름.md) | MSO 스킬셋 소개, 3개 워크플로우(리서치→기획→실행) 다이어그램, 산출물 오류 전파 시각화, 층위별 `P-Plan`·`PROV-O` 어휘 표, 작성자 메모 |
| **2** | [02-오류전파_계산.md](docs/02-오류전파_계산.md) | 오류 전파 전이 폐포 식($\text{Affected}(s)$), RBox 공리 3단계, SPARQL 조회 두 가지 방식(`01`·`04`) |
| **3** | [03-총_리스크_계산.md](docs/03-총_리스크_계산.md) | 재실행·후속 승인 단계 리소스 기반 총 리스크 산출식($\text{TotalRisk}(s)$)과 `SELECT DISTINCT` SPARQL 집계(`05`) |
| **4** | [04-검증_결과와_시스템_승격.md](docs/04-검증_결과와_시스템_승격.md) | `pyshacl` 검증, OWL 2 RL 추론 전후 비교, `ModelAgent` → `SystemAgent` 승격, 결국 '판단'이 중요한 이유 |
| **5** | [05-실패지점_탐색_그래프_통계모델.md](docs/05-실패지점_탐색_그래프_통계모델.md) | 실제 TTL 계보 그래프 위 **사전 취약 지점(SPOF: Betweenness·베이즈)** + **사후 근본 원인(RCA: DAG 인과 고립)** 탐색 모델 ([실행 코드](scripts/failure_localization.py)) |

---

## 2. 실습 파일 구성 (실무 4종 세트)

| 폴더 | 파일 | 역할 |
|---|---|---|
| `ontology/` | [workflow-tbox.ttl](ontology/workflow-tbox.ttl) | **TBox·RBox:** `P-Plan` 설계 층 + `PROV-O` 실행 층 분류, 배타 공리(`AllDisjointClasses`), 역관계(`inverseOf`), 관계 연쇄(`propertyChainAxiom`), 전이 공리(`TransitiveProperty`), 리소스 속성 |
| `data/` | [workflow.ttl](data/workflow.ttl) | **ABox (설계 층 — `P-Plan`):** Workflow A(병렬 리서치·비교 보고서) → Workflow B(사업 기획안) → Workflow C(사업 실행·모니터링) 설계도 및 단계별 리소스 |
| `data/` | [artifacts.ttl](data/artifacts.ttl) | **ABox (실행 층 — `PROV-O`):** 실제 실행(`ExecutionRun`), 10개 `Artifact`(Workflow A→B→C 인계 포함), `prov:used` · `prov:wasGeneratedBy` · `prov:wasDerivedFrom` 및 `P-Plan` 연결 |
| `shapes/` | [workflow-shapes.ttl](shapes/workflow-shapes.ttl) | **SHACL 검증:** `Eval` 입력 슬롯·기준 필수, 산출물 위치·슬롯 연결 필수, 실행 기록의 설계 단계·담당 주체 누락 금지 |
| `queries/` | [01-오류_전파_범위.rq](queries/01-오류_전파_범위.rq) | 추론기 없이 `prov:wasDerivedFrom+`와 `p-plan:correspondsToStep`으로 오류 영향 산출물·재실행 단계 조회 |
| `queries/` | [02-원인_역추적.rq](queries/02-원인_역추적.rq) | 최종 보고서에서 상류 원천 산출물과 실제 실행(`Activity`)·담당 주체(`prov:Agent`) 역추적 |
| `queries/` | [03-사람_승인_경로.rq](queries/03-사람_승인_경로.rq) | 설계도에서 자동 검증(`Eval`) → 사람(`HumanAgent`) 승인(`Decision`)으로 이어지는 HITL 경로 조회 |
| `queries/` | [04-추론된_오류_영향.rq](queries/04-추론된_오류_영향.rq) | OWL RBox 추론(관계 연쇄 + 전이) 후 `wf:impacts` 한 줄로 오류 전파 조회 |
| `queries/` | [05-총_리스크_산출.rq](queries/05-총_리스크_산출.rq) | 재실행 단계 + 후속 승인 단계(`p-plan:isPrecededBy*`)의 소요 시간·실행 비용 합산 총 리스크 산출 |
| `scripts/` | [failure_localization.py](scripts/failure_localization.py) | **그래프·통계 응용:** `workflow.ttl` + `artifacts.ttl`을 직접 읽어 SPOF 위험 순위와 `LaunchMetrics` 장애 근본 원인(CausalRCA) 산출 |
