# 실습 예제 (`notes/examples/`)

> **목차:** [전체 목차 (README)](../../README.md) · **이전:** [Part 1. 온톨로지 기초](../concepts/01-문제에서_출발하기.md) · **다음:** [Part 2. 표준 어휘 지도](../standard-vocabularies/00-INDEX-표준_어휘_지도.md)

Part 1(온톨로지 기초)에서 다루는 **가상 경쟁사 시장조사** 사례의 RDF 데이터(`Turtle`)와 조회 쿼리(`SPARQL`) 예제 모음입니다.

---

## 시장조사 예제 (`market-research/`)

관련 본문: [3장. 공통 의미와 개별 사실 나누기](../concepts/03-0-공통_의미와_개별_사실.md) · [5장. 필요한 정보 찾기](../concepts/05-0-필요한_정보_찾기.md) · [5장a. 자주 묻는 질문 예시](../concepts/05-1-자주_묻는_질문_예시.md)

### 데이터 (`data/` — `ABox`)

| 파일 | 설명 |
|---|---|
| [요금제.ttl](market-research/data/요금제.ttl) | A사(`TeamBoard` — Basic/Team 요금제)와 B사(`Workspace` — 가격 미확인 `BPlan`)의 가상 요금제 사실 |
| [경쟁관계.ttl](market-research/data/경쟁관계.ttl) | A사·B사·C사 간의 가상 경쟁 관계(`ex:competesWith`) 사실 |

### 조회 쿼리 (`queries/` — `SPARQL`)

| 파일 | 다루는 질문 |
|---|---|
| [01-요금제_가격.rq](market-research/queries/01-요금제_가격.rq) | 확인된 요금제별 월 가격과 통화 조회 |
| [02-가격_자료형.rq](market-research/queries/02-가격_자료형.rq) | 가격 리터럴의 자료형(`datatype`) 확인 |
| [03-미확인_가격.rq](market-research/queries/03-미확인_가격.rq) | 월 가격이 누락된(미확인) 요금제 찾기 |
| [04-평균_가격.rq](market-research/queries/04-평균_가격.rq) | 확인된 요금제의 평균 월 가격 계산 |
| [05-경쟁_밀도.rq](market-research/queries/05-경쟁_밀도.rq) | 기업별 경쟁 관계 수(경쟁 밀도) 집계 |

---

## 에이전틱 워크플로우와 PROV-O 오류 전파 예제 (`agentic-workflow/`)

관련 본문: [3장. 공통 의미와 개별 사실](../concepts/03-0-공통_의미와_개별_사실.md) · [4장. 관계형 추론의 동작](../concepts/04-0-관계형_추론의_동작.md) · [6장b. 조사 출처와 이력 관리](../concepts/06-2-조사_출처와_이력_관리하기.md) · [V8. PROV-O](../standard-vocabularies/08-PROV-O-출처와_이력_관리.md)

AI 에이전트와 사람이 협업하는 **에이전틱 워크플로우**를 **`P-Plan`(설계도) + W3C `PROV-O`(실행·출처)** 중심으로 설계·검증하는 4종 세트(`ontology/`, `data/`, `shapes/`, `queries/`)입니다. [**MSO(Multi-Swarm Orchestrator)**](https://github.com/WMJOON/multi-swarm-orchestrator) 스킬셋의 세 핵심 계층(작업 흐름 · 산출물 공급망 · 작업 기억) 가운데 **작업 흐름(Workflow)**과 **산출물 공급망(Artifact Stream)** 두 가지만 학습용으로 축약해 옮겼으며, 앞단 산출물(`Artifact`)의 오류가 하위 산출물로 어떻게 전파되고 역추적되는지 다룹니다.

- 상세 해설: [agentic-workflow/README.md](agentic-workflow/README.md)

| 구분 | 파일 | 설명 |
|---|---|---|
| `ontology/` (`TBox·RBox`) | [workflow-tbox.ttl](agentic-workflow/ontology/workflow-tbox.ttl) | `P-Plan` + `PROV-O` 기반 클래스 계층, 배타 공리, 역관계(`inverseOf`)·관계 연쇄(`propertyChainAxiom`)·전이 공리(`wf:impacts`) |
| `data/` (`ABox` — 설계 층) | [workflow.ttl](agentic-workflow/data/workflow.ttl) | `P-Plan` 기반 설계도(Workflow A 리서치·보고서 → Workflow B 사업 기획안 → Workflow C 사업 실행), HITL |
| `data/` (`ABox` — 실행 층) | [artifacts.ttl](agentic-workflow/data/artifacts.ttl) | 실제 실행(`ExecutionRun`), 10개 `Artifact`, Workflow A→B→C 재사용 포함 `PROV-O` 계보 |
| `shapes/` (`SHACL`) | [workflow-shapes.ttl](agentic-workflow/shapes/workflow-shapes.ttl) | 산출물 위치 필수, `Eval` 검증 대상·기준 필수, 실행 주체 누락 금지 |
| `queries/` (`SPARQL`) | [01-오류_전파_범위.rq](agentic-workflow/queries/01-오류_전파_범위.rq) | 원천 산출물 오류로 오염된 하위 산출물과 워크플로우별 선택적 재실행 단계 추적 |
| `queries/` (`SPARQL`) | [02-원인_역추적.rq](agentic-workflow/queries/02-원인_역추적.rq) | 최종 보고서의 상류 원천 산출물과 생성 주체(`prov:Agent`) 역추적 |
| `queries/` (`SPARQL`) | [03-사람_승인_경로.rq](agentic-workflow/queries/03-사람_승인_경로.rq) | 자동 검증(`Eval`)에서 사람(`HumanAgent`) 승인으로 이어지는 HITL 경로 조회 |
| `queries/` (`SPARQL`) | [04-추론된_오류_영향.rq](agentic-workflow/queries/04-추론된_오류_영향.rq) | OWL 2 RL 추론 전(0건) vs 추론 후(6건 — Workflow A→B→C 전파) `wf:impacts` 조회 |
| `queries/` (`SPARQL`) | [05-총_리스크_산출.rq](agentic-workflow/queries/05-총_리스크_산출.rq) | 재실행·후속 승인 단계의 소요 시간(`17.5h`)·실행 비용(`$24.5`) 합산 총 리스크 산출 |
