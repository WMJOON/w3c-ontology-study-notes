# 3. 워크플로우와 작업 기억(Work-Memory) 실패 분석 (`03-agent-memory/`)

> **상위 안내:** [실습 예제 안내](../README.md) · **이전 예제:** [2. 에이전틱 워크플로우](../02-agentic-workflow/README.md) · **관련 본문:** [3장. 공통 의미와 개별 사실](../../01-concepts/03-0-공통_의미와_개별_사실.md) · [4장. 관계형 추론의 동작](../../01-concepts/04-0-관계형_추론의_동작.md) · [V8. PROV-O 표준 어휘](../../03-standard-vocabularies/08-PROV-O-출처와_이력_관리.md) · [C1. P-Plan 커뮤니티 확장 어휘](../../04-community-vocabularies/01-P-Plan-워크플로우와_계획_표현.md)

AI 에이전트와 사람이 함께 일하는 시스템에서 [**Multi-Swarm Orchestrator (MSO)**](https://github.com/WMJOON/multi-swarm-orchestrator) 스킬셋은 세 핵심 계층(**작업 흐름 `Workflow` · 산출물 공급망 `Artifact Stream` · 작업 기억 `Work-Memory`**)을 함께 운용합니다.

- 이전 [2. 에이전틱 워크플로우 예제](../02-agentic-workflow/README.md)가 **작업 흐름(`Workflow`) + 산출물 공급망(`Artifact Stream`)** 두 계층으로 산출물 오류 전파와 총 리스크를 다뤘다면,
- 이 예제는 **작업 흐름(`Workflow`) + 작업 기억(`Work-Memory`)** 두 계층을 순서대로 연결해, **각 워크플로우 단계에서 발생한 결정·실패·조치·회고·패턴·원칙을 개체(Individual)로 선언하고, 실패한 기억을 `SHACL` · `SPARQL` · 그래프·베이즈 통계로 분석해 다음 워크플로우로 환류하는 과정**을 정리합니다.

---

## 1. 해설 문서 (`docs/` — 순서대로 읽기)

| 순서 | 문서 | 다루는 내용 |
|---|---|---|
| **1** | [01-워크플로우와_작업기억_연결.md](docs/01-워크플로우와_작업기억_연결.md) | MSO 3계층 역할 분담, `P-Plan` 4단계 워크플로우와 `wm:` 기억 개체 15종의 연결(`wm:occurredAtStep` · `wm:guardsStep`) 다이어그램 |
| **2** | [02-실패기억_인과추적과_승격사다리.md](docs/02-실패기억_인과추적과_승격사다리.md) | `SPARQL` 4종 결과: 단계별 실패 집계, `wm:causedBy+` 2-hop 연쇄 실패 역추적, 미회고 조치(`TS_04`) 적발, 릴리스 유효성(`invalidatedBy`/`verifiedIn`) |
| **3** | [03-실패지점_그래프_통계_분석.md](docs/03-실패지점_그래프_통계_분석.md) | `pyshacl` 품질 게이트(`PASS`), 컴포넌트·단계별 베이즈 사후 장애 확률(`Beta(1, 5)`), 3계층 통합 환류 루프 |

---

## 2. 실습 파일 구성 (실무 4종 세트 + 분석 스크립트)

| 폴더 | 파일 | 역할 |
|---|---|---|
| `ontology/` | [memory-tbox.ttl](ontology/memory-tbox.ttl) | **TBox·RBox:** 기억 7종 계층(`Decision`·`IssueNote`·`TroubleShooting`·`Episode`·`Pattern`·`Principle`·`ReleaseNote`), 전이 인과(`wm:causedBy`), 워크플로우 연결(`wm:occurredAtStep`·`wm:guardsStep`), 승격·유효성 관계 |
| `data/` | [workflow-steps.ttl](data/workflow-steps.ttl) | **ABox (Workflow 설계 층 — `P-Plan`):** `CrawlStep → ExtractStep → ValidateStep → DeployStep` 4단계 파이프라인 |
| `data/` | [memories.ttl](data/memories.ttl) | **ABox (Work-Memory 개체 층 — `wm:`):** 연쇄 장애 유발 결정(`AD_01`), 무검증 적재 결정(`AD_02`), 이슈 4종(`IN_01~04`), 미회고 조치(`TS_04`), 승격 원칙(`PR_01`), 릴리스 기준점(`RN_v01~02`) |
| `shapes/` | [memory-shapes.ttl](shapes/memory-shapes.ttl) | **SHACL 검증:** 라벨·생성일·기록주체·컴포넌트 필수, `IssueNote` 심각도·손실시간 제약, `Principle`의 근거 `Pattern` 필수 |
| `queries/` | [01-실패_유발_결정_역추적.rq](queries/01-실패_유발_결정_역추적.rq) | `wm:causedBy+` 전이 경로로 1·2-hop 연쇄 실패 이슈 수와 총 손실(분) 집계 |
| `queries/` | [02-미회고_조치_탐지.rq](queries/02-미회고_조치_탐지.rq) | 종결된 `TroubleShooting` 중 아직 `Episode` 회고가 없는 누락 기억(`TS_04`) 탐지 |
| `queries/` | [03-무효화된_기억_점검.rq](queries/03-무효화된_기억_점검.rq) | 새 릴리스(`RN_v02`) 이후 폐기(`invalidatedBy`) vs 유효 재검증(`verifiedIn`) 기억 분리 |
| `queries/` | [04-단계별_실패기억_집계.rq](queries/04-단계별_실패기억_집계.rq) | `P-Plan` 워크플로우 단계별 누적 실패 이슈 수·총 손실(분)·방어 원칙(`wm:guardsStep`) 집계 |
| `scripts/` | [analyze_failure_memory.py](scripts/analyze_failure_memory.py) | **통합 분석:** `pyshacl` 검증 + `SPARQL` 4종 + 결정별 파급력 + 컴포넌트 베이즈 장애율 + 승격 퍼널 실행 |

---

### 직접 실행해보기
```bash
python3 notes/02-examples/03-agent-memory/scripts/analyze_failure_memory.py
```
