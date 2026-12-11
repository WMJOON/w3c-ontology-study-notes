# 변경 이력 (CHANGELOG)

> **목차:** [전체 목차 (README)](../README.md) · **공개 저장소 릴리즈:** [GitHub Releases](https://github.com/WMJOON/w3c-ontology-study-notes/releases)

이 문서는 **W3C 온톨로지 기초 필기노트 (`w3c-ontology-study-notes`)** 공개 저장소(`published/`)의 주요 변경 사항을 버전별로 기록합니다. 모든 항목은 **변경 내용**과 **변경 이유**를 함께 남깁니다.

---

## [v0.4] - 2026-12-11

### Added
- **표준 어휘 레퍼런스(`notes/03-standard-vocabularies/`) 13개 어휘 문서 하단에 전체 어휘 참고표 추가**
  - **이유:** 기존에는 입문자용 핵심 어휘 6~8개만 수록되어 있어, 실무 `.ttl`·질의문·검증 문서에서 낯선 표준 어휘를 만났을 때 문서 내에서 바로 찾아보기 어려웠습니다. `RDF`·`RDFS`·`OWL`·`XSD`·`SPARQL`·`SHACL`·`SKOS`·`PROV-O`·`ORG`·`ODRL`·`WAC`·`DCMI`·`OWL-Time` 13편 하단에 범주별 전체 어휘 표와 공식 스펙 링크를 보강했습니다.
- **Part 2b. 커뮤니티 · 확장 어휘 (`notes/04-community-vocabularies/`) 폴더 신설 및 `P-Plan` 레퍼런스 추가**
  - **이유:** `P-Plan`은 W3C 공식 표준(Recommendation)이 아니라 `PROV-O`의 학술·커뮤니티 확장 어휘이므로, 공식 표준 어휘(`03-standard-vocabularies/`)와 혼동되지 않도록 별도 폴더로 분리해 위상과 사용법을 안내하기 위함입니다.
  - **구성:**
    - [00-INDEX-커뮤니티_어휘_지도.md](../notes/04-community-vocabularies/00-INDEX-커뮤니티_어휘_지도.md) (`C0`): 공식 표준과 커뮤니티 확장 어휘 구분 기준, 표기 원칙, 주요 커뮤니티 어휘 목록(`P-Plan`, `PAV`, `FOAF`, `BIBO`, `OPMW`)
    - [01-P-Plan-워크플로우와_계획_표현.md](../notes/04-community-vocabularies/01-P-Plan-워크플로우와_계획_표현.md) (`C1`): 설계 층(`Plan`·`Step`·`Variable`)과 실행 층(`PROV-O`) 연결 구조, 핵심 어휘 9개, Turtle 예시, SPARQL 예측 문제, 주의사항

### Changed
- **`notes/` 하위 폴더에 학습 순서 넘버링(`01`~`04`) 적용**
  - **이유:** 알파벳 정렬 시 `community-vocabularies`가 `concepts`보다 앞에 노출되어 학습 흐름과 어긋나는 문제를 해소하기 위함입니다.
  - **변경 매핑:** `01-concepts/` · `02-examples/` · `03-standard-vocabularies/` · `04-community-vocabularies/` (전체 내부 상대 링크 일괄 갱신 및 깨진 링크 0건 검증)
- **에이전틱 워크플로우 예제([01-워크플로우와_산출물_흐름.md](../notes/02-examples/02-agentic-workflow/docs/01-워크플로우와_산출물_흐름.md))의 `P-Plan` 표기 교정**
  - **이유:** `W3C 표준 어휘(P-Plan + PROV-O)`로 적혀 있던 문구를 `W3C 표준 어휘(PROV-O)와 그 커뮤니티 확장 어휘(P-Plan)`로 바로잡아 공식 표준과 커뮤니티 어휘의 경계를 일관되게 유지하기 위함입니다.

---

## [v0.3] - 2026-12-10

### Added
- **실전 실습 예제 `02-examples/02-agentic-workflow/` (공개 저장소 `notes/02-examples/02-agentic-workflow/`) 신설**
  - **이유:** 기존 시장조사 예제(`01-market-research/`, OWA)와 대조되는 **CWA + Provenance(출처·이력)** 실전 사례를 추가해, AI 에이전트와 사람이 협업하는 워크플로우에서 앞단 산출물의 오류·의미 편향(Semantic Bias)이 어떻게 후속 판단 편향(Decision Bias)으로 전파되고 리스크를 키우는지 직접 확인·검증할 수 있도록 하기 위함입니다.
  - **구성 (실무 4종 세트 + 계산식별 `docs/` 4편):**
    - `ontology/` ([workflow-tbox.ttl](../notes/02-examples/02-agentic-workflow/ontology/workflow-tbox.ttl)): `P-Plan`(설계 층) + W3C `PROV-O`(실행·출처 층) 기반 클래스 계층, 배타 공리, 역관계(`owl:inverseOf`)·관계 연쇄(`owl:propertyChainAxiom`)·전이 공리(`wf:impacts`), 단계별 리소스 속성(`wf:effortHours`, `wf:computeCostUSD`)
    - `data/` ([workflow.ttl](../notes/02-examples/02-agentic-workflow/data/workflow.ttl), [artifacts.ttl](../notes/02-examples/02-agentic-workflow/data/artifacts.ttl)): Workflow A(병렬 리서치·비교 보고서) → Workflow B(사업 기획안·경영진 승인) → Workflow C(사업 실행·성과 모니터링) 3단 워크플로우와 10개 산출물 계보
    - `shapes/` ([workflow-shapes.ttl](../notes/02-examples/02-agentic-workflow/shapes/workflow-shapes.ttl)): 설계–실행 연결(`p-plan:correspondsToStep`·`correspondsToVariable`), 검증 기준(`wf:criteria`), 담당 주체(`prov:wasAssociatedWith`) 누락을 차단하는 SHACL 규칙
    - `queries/`: 오류 전파 범위(`01`), 원인 역추적(`02`), HITL 사람 승인 경로(`03`), OWL 2 RL 추론 전(0건)·후(6건) 대조(`04`), 재실행·후속 승인 단계 합산 총 리스크 산출(`05` — 8단계 · 17.5시간 · \$24.5)
    - `docs/`: [01-워크플로우와_산출물_흐름.md](../notes/02-examples/02-agentic-workflow/docs/01-워크플로우와_산출물_흐름.md) · [02-오류전파_계산.md](../notes/02-examples/02-agentic-workflow/docs/02-오류전파_계산.md) · [03-총_리스크_계산.md](../notes/02-examples/02-agentic-workflow/docs/03-총_리스크_계산.md) · [04-검증_결과와_시스템_승격.md](../notes/02-examples/02-agentic-workflow/docs/04-검증_결과와_시스템_승격.md)
  - **설계 배경:** 작성자가 운영 중인 [Multi-Swarm Orchestrator (MSO)](https://github.com/WMJOON/multi-swarm-orchestrator) 스킬셋의 3계층(작업 흐름 · 산출물 공급망 · 작업 기억) 중 앞의 2계층을 학습용으로 축약해 옮겼습니다.

---

## [v0.2] - 2026-12-10

### Added
- **Part 2. 표준 어휘 레퍼런스 (`notes/03-standard-vocabularies/`) 15개 문서 정식 편입 (`00-INDEX` ~ `14-OWL-Time`)**
  - **이유:** `v0.1`에서 공개한 Part 1(기초 개념)만으로는 실무 `.ttl`·질의문·검증 문서를 리뷰할 때 표준 어휘를 바로 찾아보기 어려워, 자주 반복되는 핵심 어휘 레퍼런스를 공개 저장소에서 함께 제공하기 위함입니다.
- **실습 예제 (`02-examples/` → `published/notes/02-examples/`) 폴더 신설 (`01-concepts/`와 `03-standard-vocabularies/` 사이 배치)**
  - **이유:** 개념 학습(Part 1) 직후 가상 시장조사 데이터(`요금제.ttl`, `경쟁관계.ttl`)와 SPARQL 쿼리 5종을 직접 확인한 뒤 표준 어휘 레퍼런스(Part 2)로 넘어가도록 학습 흐름을 연결하고, 본문 내 깨져 있던 예제 링크를 해소하기 위함입니다.
- **3장 ([공통 의미와 개별 사실 나누기](../notes/01-concepts/03-0-공통_의미와_개별_사실.md))에 `RBox` 설명 별도 절(3.3) 신설**
  - **이유:** 실무 파일 분리 기준은 아직 명확하지 않더라도, 개념을 이해하고 보니 분류 규칙(`TBox`)과 관계 규칙(`RBox`)을 분리해서 바라보는 편이 훨씬 명확하며 4장에서 다루는 대칭·전이·역관계·관계 연쇄 추론을 이해하기 쉬워지기 때문입니다.
- **변경 이력 문서 (`docs/CHANGELOG.md`) 신설**
  - **이유:** 공개 저장소 독자가 버전별로 무엇이 왜 추가·변경되었는지 한눈에 파악할 수 있도록 변경 기록과 이유를 체계적으로 남기기 위함입니다.

### Changed
- **4장 ([관계형 추론의 동작](../notes/01-concepts/04-0-관계형_추론의_동작.md)) 6개 공리에 `TBox` / `RBox` 구분 병기**
  - **이유:** 3장에서 분리한 `TBox`·`RBox` 개념을 4장의 실제 추론 공리(분류 계층·배타 = `TBox`, 대칭·전이·역관계·연쇄 = `RBox`)에 바로 연결해 일관된 멘탈 모델을 유지하기 위함입니다.
- **부록 ([용어 사전 및 참고 자료](../notes/01-concepts/appendix-용어사전_참고자료.md))에 `RBox` 항목 추가 및 `TBox` 설명 보완**
  - **이유:** 본문에서 `TBox`·`RBox`·`ABox` 3축을 도입한 만큼 용어 대조표에서도 세 개념을 나란히 참조할 수 있도록 맞추기 위함입니다.
- **[표준 어휘 지도](../notes/03-standard-vocabularies/00-INDEX-표준_어휘_지도.md)의 `한눈에 보는 8가지 표준 스택` 다이어그램 섹션을 문서 하단(4절)으로 이동**
  - **이유:** 상단에 길고 복잡한 `drawio` 다이어그램 블록이 먼저 노출되어 첫인상이 부담스러웠기 때문에, 읽기 쉬운 어휘 트랙 표를 앞쪽에 배치하고 스택 다이어그램은 참고용으로 맨 아래로 내렸습니다.
- **공개 저장소 `README.md` 목차 확장 및 내부 상대 링크 정리**
  - **이유:** Part 1 · 실습 예제 · Part 2 구조를 첫 화면에서 바로 탐색할 수 있게 하고, 상위 작업 저장소 전용 경로(`../../docs/04-목차.md`, `../../02-examples/`)로 인해 공개 저장소에서 깨지던 링크를 0건으로 정리하기 위함입니다.

---

## [v0.1] - 2026-12-10

### Added
- **Part 1. 온톨로지 기초 (`notes/01-concepts/`) 21개 문서 초기 공개 (1~7장 및 부록)**
  - **이유:** 작업용 저장소(기획 문서·DDS·work-memory 등)와 분리해 대외 공개 가능한 기초 학습 노트를 먼저 독립 배포하기 위함입니다.
- **비개발 직군 눈높이에 맞춘 `README.md` 개편 및 시작하기 안내(M0) 통합**
  - **이유:** 기획·PM·리서치·운영 등 비개발 직군 독자가 저장소 첫 화면에서 이 노트의 목적, 읽는 방법, 전체 목차를 부담 없이 파악할 수 있도록 진입 장벽을 낮추기 위함입니다.
- **`v0.1` 안내 문구, 작성자 LinkedIn 링크 및 GitHub Release 발행**
  - **이유:** 초판 학습 노트로서 피드백과 오류 제보를 받을 창구를 열고, 첫 공개 시점의 스냅샷을 `v0.1` 태그로 고정하기 위함입니다.

[v0.4]: https://github.com/WMJOON/w3c-ontology-study-notes/compare/v0.3...v0.4
[v0.3]: https://github.com/WMJOON/w3c-ontology-study-notes/compare/v0.2...v0.3
[v0.2]: https://github.com/WMJOON/w3c-ontology-study-notes/compare/v0.1...v0.2
[v0.1]: https://github.com/WMJOON/w3c-ontology-study-notes/releases/tag/v0.1
