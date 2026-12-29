# 변경 이력 (CHANGELOG)

> **목차:** [전체 목차 (README)](../README.md) · **공개 저장소 릴리즈:** [GitHub Releases](https://github.com/WMJOON/w3c-ontology-study-notes/releases)

이 문서는 **W3C 온톨로지 기초 필기노트 (`w3c-ontology-study-notes`)** 저장소의 주요 변경 사항을 버전별로 기록합니다. 모든 항목은 **변경 내용**과 **변경 이유**를 함께 남깁니다.

---

## [v0.6.0] - 2026-12-29

### Added
- **실습 예제 5. Agent System 골든셋 온톨로지 (`notes/02-examples/05-agent-golden-set/`) 신설**
  - **이유:** 챗봇·에이전트 평가용 골든셋을 평면 JSON/CSV로 관리할 때 생기는 정답 불일치, 조회 전 정보 유출, 중복 발화, 리스크 존 누락 문제를 TTL 정본 + SHACL 품질 게이트 + SPARQL 자동 추출로 해결하는 실무 패턴을 보여 주기 위함입니다.
  - **구성:** `gs:` TBox/RBox 분리(`agent-golden-tbox.ttl`, `agent-golden-rbox.ttl`), 데이터 없는 초본(`policy-draft`) 정상 ABox(51세션 · 109턴) + `W48→W49` confidence 분포 변화 및 후보 의도 2건, 음성 테스트용 위반 ABox 41종(`V1~V41`), SHACL Core+SPARQL shapes, SPARQL 10종, 실행·검증·JSON/CSV 변환 스크립트, 해설 문서 9편(`01`~`09` 읽기 순서 정렬)
  - **계층형 골든셋 JSON 산출물 및 보호 계층·ERD:** `output/`(`골든셋-세션.json`, `골든셋-실행궤적.json`, `골든셋-세션.csv`)을 추가해 `input{text, attached}`, `session_history`(최대 5턴), `context`/`extracted_context`/`updated_context`(후보 선택지 객체 리스트), `expected_activity`, `guide`를 계층화했습니다. Out-of-Band 인증 주입·PII 분리 보호 계층 인프라와 13엔티티 감사 ERD([08번 문서](../notes/02-examples/05-agent-golden-set/docs/08-실행_근거_저장_스키마와_ERD.md)), 관측층(골든셋 JSON)↔해석층(`Intent`·`DialogueAct` 1:N) 분리 및 버저닝 원칙([01번 문서](../notes/02-examples/05-agent-golden-set/docs/01-워크플로_분기와_정답_구조.md) · [09번 문서](../notes/02-examples/05-agent-golden-set/docs/09-초본에서_운영으로_후보의도와_신뢰도_변화.md))을 정리했습니다.
- **5번 예제에 턴 함수와 slot filling 추가 ([02번 문서](../notes/02-examples/05-agent-golden-set/docs/02-턴_함수와_슬롯_채우기.md))**
  - **이유:** 골든셋 한 행을 `f(질문, 컨텍스트, 정책) → (기대 답변, 기대 행동, 갱신된 컨텍스트)`로 보면, 정책 개체가 없고 API 조회 결과가 컨텍스트 밖의 문자열로 있으며 본인 확인과 주문 선택이 실제보다 한 턴 먼저 확보되는 것으로 적혀 있었습니다. 같은 입력에 다른 정답을 적어도 검증을 통과했습니다.
  - **구성:** 값의 출처(`UserKnown`·`SystemKnown`)를 가진 슬롯, 의도별 필수 여부를 정하는 `Policy`·`SlotRequirement`, 값·상태·유입 경로를 가진 `ContextItem`, 정답을 계산해 비교하는 `turn_function.py`, 세션 4개 → 37개(턴 78개), 정책에서 계산한 대화 유형 그래프의 전이 48개 전수 검증, 같은 발화의 정답 차이 조회(`10번 쿼리`), 위반 18종(`V9`~`V26`)
  - **관점:** 챗봇의 답변이 아니라 Agent System의 판단·도구 사용·상태·답변을 평가하도록 용어를 바꾸고(`LookupAction` → `Tool` 등), 도구 입력과 순서를 담은 실행 궤적 JSON을 추가했습니다. 컨텍스트를 `state`(key:value)와 `conversation_history`로 나누고, AWS IAM처럼 권한(`Permission`)을 `Agent`(`prov:Person`·`prov:SoftwareAgent`)나 `Group`에 붙입니다. 본인 확인 결과는 참·거짓이 아니라 확인된 `ctx.user_id`로 남기고, 다른 Agent가 대신 요청하면 User가 위임마다 고른 선택(도구별 선택·대화 중 선택 변경·만료/철회 포함)을 따릅니다([03번 문서](../notes/02-examples/05-agent-golden-set/docs/03-Agent_권한.md)).
  - **Write 안전장치·채점기:** 상태 변경 도구(`CancelOrder`, `RestoreOrder`)의 건별 승인·`idempotency_key` 중복 실행 방지·보상 트랜잭션 롤백([04번 문서](../notes/02-examples/05-agent-golden-set/docs/04-상태_변경_도구와_안전장치.md))과, 실제 Agent 실행 기록을 5개 축으로 채점하는 평가기(`scripts/evaluate_agent_traces.py`, [07번 문서](../notes/02-examples/05-agent-golden-set/docs/07-실행_기록_채점과_평가기.md))를 추가했습니다. 폴더명을 `05-agent-golden-set`으로 정리했습니다.
  - **호환성:** `verificationPassed`·`mockContext`·`requiresContext`·`producesContext`·`conversationHistory`·`needsVerification`을 없앴고, `handoffToHuman`은 `isEscalation`으로, 행동 `handoff_to_agent`는 `escalate`로 바꿨습니다. 추출 결과의 10개 열 이름은 그대로이지만 `mock_context`는 `ctx.*` 키로 된 컨텍스트 전체를 담고, 주문 선택 요청의 `expected_action`은 `LookupOrder -> ask_order_selection`입니다. 짧은 대답 발화에는 `hasIntent`가 없습니다.

### Changed
- **Part 1 개념 노트를 "선언" 관점으로 재서술** ([M2](../notes/01-concepts/02-0-온톨로지의_뼈대.md) · [M3](../notes/01-concepts/03-0-공통_의미와_개별_사실.md) · [M4](../notes/01-concepts/04-0-관계형_추론의_동작.md))
  - **이유:** 트리플·TBox/RBox/ABox·공리를 각각 다른 개념으로 처음 만나면 입문자가 한꺼번에 받아들이기 어렵습니다. "온톨로지에 적는 모든 문장은 선언이고, 선언에는 개별 대상·분류·관계에 대한 것이 있으며, 선언하지 않았지만 따라오는 문장이 함의다"라는 하나의 틀로 묶으면 더 직관적이라고 판단했습니다.
  - **구성:** M2 §2.2에 한 방향 사실 선언(철수의 부모는 영희다 / 영희의 자식은 철수다)을 도입 예시로 추가하고, §2.3을 "약속도 선언한다"로 다시 썼습니다. M3 §3.1을 "무엇에 대한 선언인가"로 다시 정리했습니다. M4 §4.2 ④ 역관계에 `ex:hasParent owl:inverseOf ex:hasChild` 예시와 "두 방향을 모두 직접 선언하면 서로 어긋날 수 있다"는 점을 추가했습니다. 앵커 사례(시장조사)는 유지하고 가족 예시는 짧은 도입으로만 씁니다.
- **[부록 용어사전](../notes/01-concepts/appendix-용어사전_참고자료.md)과 `용어집.ttl`에 `선언(Statement)` 항목 추가**
  - **이유:** 이 필기노트는 "선언"을 넓은 뜻(참이라고 적어 둔 모든 문장)으로 씁니다. OWL 명세의 좁은 용어 `Declaration`(이름의 종류를 알리는 문장)과 혼동하지 않도록 구분을 명시했습니다.
- **작업본과 공개 저장소를 `w3c-ontology-study-notes/` 단일 저장소로 통합**
  - **이유:** `ontology/` 작업본과 `ontology/published/` 공개 서브모듈을 이원화하면 동기화 누락과 드리프트가 발생합니다. `data-analysis-study-note/`와 동일하게 기획 문서(`docs/01~04`, `docs/dds/`), `용어집.ttl`, 본문(`notes/`)을 하나의 저장소에서 관리합니다.

---

## [v0.5.3] - 2026-12-19

### Changed
- **4번 예제를 "Work Memory 기반 워크플로 최적화"로 재편: [`README`](../notes/02-examples/04-trust-calibration-kpi/README.md)**
  - **이유:** 실패를 모델 탓으로 돌리지 않고 업무·단계·맥락·자원 조합에서 찾아, 사람이 승인한 개선을 같은 조건에서 검증하는 흐름을 보여 주기 위함입니다.
  - **구성:** 실행 이력 TBox(`wf:`, `p-plan`·`prov`·`wm:` 재사용), 시드 고정 가상 실행 로그 720건(MSO auditlog 봉투), KPI 12종과 결과 112개(로그 SHA-256 포함), Beta-Binomial 조건부 실패 확률, 결정 시점 변수만 쓴 상호작용 분석, 실행 그래프 SPARQL 07~11, 개선 제안·승인·정책 개정 SHACL, 맥락 보정 전후 비교, 회귀 테스트 14개, 해설 문서 00~06
- **이전 신뢰 보정 KPI 문서를 `docs/trust-calibration/`으로 이전**
  - **이유:** 내용은 그대로 두고 새 구조의 04 문서(인간 개입과 신뢰 보정)에서 잇습니다. 예전 경로 6곳에는 새 위치를 알리는 안내 파일을 두어 외부 링크가 깨지지 않게 했습니다. 폴더 이름도 유지합니다.

---

## [v0.5.2] - 2026-12-19

### Added
- **4번 예제에 분석 도구 연동(수집 층) 추가: 해설 [`04-분석도구_연동.md`](../notes/02-examples/04-trust-calibration-kpi/docs/04-분석도구_연동.md)**
  - **이유:** 실무에서 수용률 같은 leaf는 제품 분석 도구(예: Mixpanel·Amplitude)에서 API로 가져옵니다. 이벤트 정의 버전(`EventDefinition`)과 조회 실행(`QueryRun`, `prov:Activity`)을 남겨 숫자가 어떻게 얻어졌는지까지 맥락을 고정하기 위함입니다.
  - **구성:** 가상 API 응답 JSON과 적재 스크립트, 이벤트 정의 변경 영향 질의(06), 조회 실행 SHACL
- **4번 예제에 행동 지표 순위 분석 추가: 해설 [`05-행동지표_분석.md`](../notes/02-examples/04-trust-calibration-kpi/docs/05-행동지표_분석.md)**
  - **이유:** 출처 확인 후 수정, 되돌림 같은 행동 지표 중 AI 실패·과잉 의존과 가장 연관된 지표를 찾는 방법(Fisher 검정+BH 보정, 단일 지표 AUC, permutation importance)을 보여 주기 위함입니다.
  - **구성:** 지표 정의 TTL(가설·이벤트 규칙·시점), 가상 행동 기록, AI 실패와 과잉 의존을 나눈 분석 3종, 네 가지 상황(누가 맞고 누가 틀렸나), 가설·정의는 사람이 정하는 영역이라는 설명, 실제 데이터에 적용하는 절차

### Fixed
- **RAIR v1.1의 조언 전 잠금 조건을 실제 계산에 반영**
  - **이유:** v1.1이 v1.0과 같은 피연산자를 써서 "v1.1에서 무효화"가 데이터로 뒷받침되지 않았습니다. 에피소드에 `tc:hLocked`를 두고 v1.1 전용 피연산자·SHACL·재계산을 추가했습니다(P3: 38/40 → 30/32).
- **가상 행동 데이터의 정합성과 데이터 누수**
  - **이유:** 행동을 수용 여부와 무관하게 생성해 수용하지 않은 에피소드에서도 '바로 적용'이 나왔습니다. 생성 규칙과 정합성 검사를 고쳤고, 지표에 알 수 있는 시점(결정 전·순간·뒤)을 표시해 실시간 예측에는 결정 전 지표만 쓰도록 분리했습니다.

---

## [v0.5.1] - 2026-12-19

### Added
- **4번 예제에 KPI 해설 문서 [`00-KPI_해설.md`](../notes/02-examples/04-trust-calibration-kpi/docs/00-KPI_해설.md) 추가 (먼저 읽기)**
  - **이유:** 온톨로지 구조를 보기 전에 수용률·RAIR·RSR이 각각 무엇을 재는지 알아야 예제를 따라올 수 있어서, 에피소드 기록(H·A·F), 네 칸 표, P2 데이터 계산, 수용률이 같아도 RSR이 80%와 20%로 갈리는 두 세계 비교, 계산이 막히는 두 경우를 정리했습니다.

---

## [v0.5] - 2026-12-19

### Added
- **실습 예제 3. 에이전트 작업 기억 (`notes/02-examples/03-agent-memory/`) 신설**
  - **이유:** 2번 예제가 다룬 작업 흐름(`Workflow`)·산출물 공급망(`Artifact Stream`)에 이어, MSO의 세 번째 계층인 작업 기억(`Work-Memory`)을 워크플로우와 연결해 실패 기억이 회고·패턴·운영 원칙으로 승격되는 과정을 실습하기 위함입니다.
  - **구성:** `wm:` 기억 7종 TBox·RBox(전이 인과 `wm:causedBy`), `P-Plan` 4단계 워크플로우 ABox, SHACL 품질 게이트, SPARQL 4종(실패 유발 결정 역추적·미회고 조치 탐지·릴리스 유효성·단계별 집계), 베이즈 장애율 분석 스크립트, 해설 문서 3편
- **실습 예제 4. 신뢰 보정 KPI 해석 (`notes/02-examples/04-trust-calibration-kpi/`) 신설**
  - **이유:** 운영에서 보는 leaf 신호(수용률)를 RAIR·RSR 같은 root 지표로 읽는 일은 데이터만으로 갈리지 않는 인과 해석입니다. 그 해석을 근거·판단자·시점과 함께 `PROV-O` 판단 개체로 남기고, 사후 정답으로 확인·갱신하는 방법을 3번 예제와 같은 형식으로 보여 주기 위함입니다.
  - **구성:** `tc:` 예시 어휘 TBox(지표 정의 층 + 관측 → 해석 판단 → 상태 추정 → 정책 → 개입 → 결과 폐루프 층), 가상 에피소드 325건, SHACL 제약(분모가 0이면 미정의·최초 판단 없는 로그로는 RAIR 계산 불가·규칙 승격 조건)과 위반 예시 4종, SPARQL 5종(재계산·미확인 판단·개입 역추적·정의 버전 유효성·해석 규칙 승격 후보), `pyshacl` + `pyoxigraph` 분석 스크립트, 해설 문서 3편
- **2번 에이전틱 워크플로우 예제에 실패 지점(SPOF)·근본 원인(CausalRCA) 탐색 모델 추가**
  - **이유:** 오류 전파와 총 리스크 계산에 더해, 그래프·통계로 어느 단계가 단일 실패 지점인지와 근본 원인 후보를 찾는 방법을 보여 주기 위함입니다.
- **`notes/` 및 하위 폴더(`01-concepts`·`03-standard-vocabularies`·`04-community-vocabularies`)별 README 추가**
  - **이유:** 폴더 단위로 들어왔을 때도 해당 파트의 문서 목록과 읽는 순서를 바로 확인할 수 있게 하기 위함입니다.

### Fixed
- **GitHub 렌더링 오류 일괄 보정 (볼드-구두점+한글 73건, 단행 `$$` 블록 다행화 및 알파벳 매크로)**
  - **이유:** GFM에서 `**…**` 바로 뒤에 한글이 붙거나 한 줄짜리 `$$` 수식을 쓰면 강조·수식이 깨져 보이는 문제를 해소하기 위함입니다.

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

[v0.5.2]: https://github.com/WMJOON/w3c-ontology-study-notes/compare/v0.5.1...v0.5.2
[v0.5.1]: https://github.com/WMJOON/w3c-ontology-study-notes/compare/v0.5...v0.5.1
[v0.5]: https://github.com/WMJOON/w3c-ontology-study-notes/compare/v0.4...v0.5
[v0.4]: https://github.com/WMJOON/w3c-ontology-study-notes/compare/v0.3...v0.4
[v0.3]: https://github.com/WMJOON/w3c-ontology-study-notes/compare/v0.2...v0.3
[v0.2]: https://github.com/WMJOON/w3c-ontology-study-notes/compare/v0.1...v0.2
[v0.1]: https://github.com/WMJOON/w3c-ontology-study-notes/releases/tag/v0.1
