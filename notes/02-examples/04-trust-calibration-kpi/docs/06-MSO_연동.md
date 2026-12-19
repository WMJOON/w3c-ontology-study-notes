# 6. MSO 연동

> **목차:** [예제 안내](../README.md) · **이전:** [5. 워크플로 개선과 효과 검증](05-워크플로_개선과_효과검증.md)

이 예제의 구조를 MSO 스킬 팩에 연결하는 방향을 정리합니다. 지금은 **설계 방향만** 적습니다. MSO 코드는 이 예제의 검증이 끝난 뒤 별도 작업으로 바꿉니다.

## 6.1 역할 분담

| MSO 스킬 | 연동 역할 | 이 예제에서 대응하는 것 |
|---|---|---|
| `mso-work-memory` | 실행과 판단 기록 축적 | 실행 로그(JSONL, 같은 봉투), `wm:UserDecision`·`wm:IssueNote`·Episode·Pattern·Principle |
| `mso-graph-observability` | 실행 경로와 성과 관측 | 상태 전이·재작업 루프·역추적 질의(07~09) |
| `mso-workflow-optimizer` | 실패 조건 분석과 개선안 제안 | `analyze_workflow.py`, `wf:OptimizationProposal` |
| `mso-workflow-design` | 승인된 워크플로 변경 반영 | `wf:PolicyRevision` → `wf:WorkflowVersion` |

## 6.2 최적화 루프

```mermaid
flowchart LR
  E["Execute<br>실행"] --> O["Observe<br>로그·KPI"]
  O --> V["Evaluate<br>독립 평가"]
  V --> A["Analyze<br>분석"]
  A --> P["Propose<br>개선 제안"]
  P --> H{{"Approve<br>사용자 승인"}}
  H --> R["Revise<br>정책 개정"]
  R --> E
  R -.->|개선 안 되면 rollbackTo| E
```

| 단계 | 산출물 | 누가 |
|---|---|---|
| Execute | `execution-step` 기록 | 워크플로 실행기 |
| Observe | `workflow-run` 요약, KPI 결과(로그 해시 포함) | 결정론적 집계 |
| Evaluate | `wf:Evaluation` (독립 평가 여부 표시) | 평가자 (사람 또는 별도 검증) |
| Analyze | 조건부 실패 확률, 그래프 분석 | optimizer (읽기 전용) |
| Propose | `wf:OptimizationProposal` | optimizer |
| Approve | `wm:UserDecision` | **사람** |
| Revise | `wf:PolicyRevision`, 새 `wf:WorkflowVersion` | workflow-design |

## 6.3 지키는 경계

- optimizer는 읽기 전용입니다. workflow TTL을 고치거나 정책을 바꾸지 않습니다. 이 예제의 분석 스크립트도 로그와 TTL을 읽기만 하고, 쓰는 파일은 집계 결과뿐입니다.
- 정책 개정에는 사용자 결정이 있어야 합니다. SHACL이 `wf:approvedBy`가 없는 개정과 승인 범위 밖 제안을 반영한 개정을 막습니다.
- 개정에는 되돌릴 버전(`wf:rollbackTo`)이 있어야 합니다. 개선되지 않는 정책은 되돌립니다.

## 6.4 실제 MSO에 옮길 때 남은 일

| 항목 | 내용 |
|---|---|
| 로그 | 실행기가 auditlog 봉투로 `execution-step`·`workflow-run`을 남기도록 계측. 필드는 [01 문서](01-실행이력_온톨로지.md#13-원시-로그와-rdf의-경계) |
| 평가 | 독립 평가를 붙이는 절차와 `evaluation_ref` 기록. 평가가 없으면 조용한 실패율을 내지 않음 |
| 최초 판단 | 사람 검토에서 RAIR를 쓰려면 AI 산출물을 보이기 전 판단을 잠가 기록 |
| optimizer 출력 | 제안을 `wf:OptimizationProposal` 형태(근거·기준값·실패 조건·변경·효과·비용·검증 방법)로 내기 |
| 실험 | 관측 비교로 고른 후보를 같은 기간 나눠 돌리기 |

## 6.5 맺음말

목표는 모델을 믿게 만드는 것이 아니라, 반복 실행과 검증으로 **믿고 맡길 수 있는 워크플로**를 만드는 것입니다. 수렴은 최적화의 목표일 뿐 저절로 보장되지 않습니다. 모델 버전과 환경이 바뀌면 다시 평가하고, 나아지지 않은 정책은 되돌립니다.
