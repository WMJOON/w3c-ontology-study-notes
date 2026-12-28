# 실습 예제 (`notes/02-examples/`)

> **목차:** [전체 목차 (README)](../../README.md) · **이전:** [Part 1. 온톨로지 기초](../01-concepts/01-문제에서_출발하기.md) · **다음:** [Part 2. 표준 어휘 지도](../03-standard-vocabularies/00-INDEX-표준_어휘_지도.md)

Part 1(온톨로지 기초)과 Part 2(표준 어휘)의 개념을 실제 `Turtle` · `SHACL` · `SPARQL` 파일로 확인해 볼 수 있는 실습 예제 모음입니다.

---

## 예제 목록

| 번호 | 예제 | 성격 | 핵심 내용 | 바로가기 |
|---|---|---|---|---|
| **1** | **시장조사 예제** (`01-market-research/`) | OWA (열린 세계) | 가상 경쟁사 요금제·경쟁 관계 `ABox` 데이터와 가격·미확인·평균·경쟁 밀도 `SPARQL` 쿼리 5종 | [1. 시장조사 예제](01-market-research/README.md) |
| **2** | **에이전틱 워크플로우 예제** (`02-agentic-workflow/`) | CWA + Provenance | `P-Plan` + W3C `PROV-O` 기반 3단 워크플로우(리서치→기획→실행), 산출물 오류 전파·총 리스크 계산, SPOF·CausalRCA 탐색 | [2. 에이전틱 워크플로우 예제](02-agentic-workflow/README.md) |
| **3** | **에이전트 작업 기억 예제** (`03-agent-memory/`) | Work-Memory + RCA | 결정·이슈·조치·회고·패턴·원칙을 개체(Individual)로 선언하고 실패 기억을 `SHACL`·`SPARQL`·베이즈·그래프로 분석 | [3. 에이전트 작업 기억 예제](03-agent-memory/README.md) |
| **4** | **Work Memory 기반 워크플로 최적화 예제** (`04-trust-calibration-kpi/`) | 워크플로 최적화 + Provenance | 실행 이력(실행·턴·단계 실행·버전)을 남기고, 조합별 실패 확률(Beta-Binomial)·실행 그래프(최초 오류 역추적·재작업 루프)·인간 개입을 분석해 개선안을 사람이 승인한 뒤 같은 조건에서 효과를 비교. 이전 판(신뢰 보정 KPI 해석)은 `docs/trust-calibration/`에 유지 | [4. 워크플로 최적화 예제](04-trust-calibration-kpi/README.md) |
| **5** | **Agent System 골든셋 온톨로지 예제** (`05-agent-golden-set/`, 작업 중) | 초본 → 근거(Evidence) 출처·권한·Write 안전장치 → 6축 실행 기록 채점 + SHACL | 데이터 없이 정책·API 명세로 골든셋 초본(`policy-draft`)을 TTL 선언하고, 의도 후보 명확화(Disambiguation)·자의적 판단 차단·근거 출처 적합성(`allowedOrigin`)·운영 `confidence` 분포 변화·위반 41종 음성 테스트·실제 Agent 실행 기록 6축 채점을 실습 | [5. Agent System 골든셋 예제](05-agent-golden-set/README.md) |
