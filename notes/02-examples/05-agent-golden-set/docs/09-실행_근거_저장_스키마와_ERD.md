# 09. 실행 근거(Evidence) 보호 계층과 저장 ERD

> **Part 4. 평가와 운영 폐루프** · **상위 문서:** [5. Agent System 골든셋 온톨로지 예제](../README.md) · **이전:** [08. 실행 기록 채점과 평가기](08-실행_기록_채점과_평가기.md) · **다음:** [03. 초본에서 운영으로](03-초본에서_운영으로_후보의도와_신뢰도_변화.md)

---

## 1. 왜 보호 계층과 별도의 실행 근거 저장 스키마가 필요한가

대화 로그(`text`와 `answer`)만 남기면 **Agent가 근거(Evidence)를 보고 행동했는지, 아니면 자의적으로 해석했는지** 사후 검증할 수 없다. 반대로 실행 기록을 그대로 쌓으면 인증 원문·개인식별정보(PII)·주문 정보가 LLM이나 평가 파이프라인으로 유출될 위험이 생긴다.

따라서 프로덕션 인프라는 두 가지를 동시에 만족해야 한다.

1. **보안 경계(Out-of-Band Auth & PII 격리):** 본인 확인 원문과 실제 식별자는 **LLM과 `session_history`에 절대 보내지 않고**, 서버 세션(`SESSION_VERIFICATION`)에서 **Tool Gateway(PEP)로 자동 주입**한다.
2. **근거 감사 가능성(Evidence Integrity):** 비식별·토큰화된 로그 위에서도 **입력 · 의도 후보 · 권한 검사 · 도구 실행 · 슬롯 근거(`SLOT_EVIDENCE`)** 의 인과 사슬을 외래 키(FK)로 끝까지 추적할 수 있어야 한다.

---

## 2. 민감정보 보호 계층과 인프라 아키텍처

**인증(`SESSION_VERIFICATION`)은 세션 단위**로 LLM을 우회해 PEP(Tool Gateway)에 자동 주입하고, **Elicitation(`ELICITATION_EVENT`: 동의·건별 승인)은 Activity(도구/액션) 단위**로 실행 직전 PEP가 검증한다.

```mermaid
flowchart TB
    classDef edge fill:#eff6ff,stroke:#2563eb,color:#1e3a8a
    classDef runtime fill:#ecfdf5,stroke:#059669,color:#065f46
    classDef vault fill:#fef2f2,stroke:#dc2626,color:#7f1d1d
    classDef audit fill:#fefce8,stroke:#ca8a04,color:#713f12
    classDef eval fill:#f5f3ff,stroke:#7c3aed,color:#4c1d95

    User["User / Personal Agent"]

    subgraph Z0["Zone 0 · 경계 보호 및 Out-of-Band 인증 계층 (DMZ / Ingress)"]
        direction LR
        GW["API Gateway<br>(mTLS · AuthN · Rate Limit)"]:::edge
        PII["PII Redaction & Tokenization<br>(전화번호 · 주소 · 계좌 마스킹/토큰화)"]:::edge
        VER["Verification Service<br>(본인 확인 원문 격리 · LLM 우회)"]:::edge
    end

    subgraph Z1["Zone 1 · 실행 및 권한 통제 계층 (Private Runtime)"]
        direction LR
        AGENT["Agent Runtime (LLM)<br>(비민감 상태 is_verified만 수신)"]:::runtime
        PEP["Policy & Tool Gateway (PEP/PDP)<br>(세션 user_id 자동 주입 · Elicitation 검증<br>Deny 우선 · 위임 만료/철회 · Idempotency)"]:::runtime
        TOOLS["Backend Tools<br>(LookupOrder · LookupShipment · CancelOrder)"]:::runtime
    end

    subgraph Z2["Zone 2 · 민감정보 분리 저장 계층 (Protected Data Plane)"]
        direction LR
        SESS_AUTH[("Session Auth Store<br>(SESSION_VERIFICATION<br>세션 바인딩 신원 · 단기 TTL)")]:::vault
        VAULT[("PII Vault + KMS<br>(원문 발화 · 식별자 매핑<br>Envelope Encryption · 단기 TTL)")]:::vault
        OBJ[("Encrypted Object Storage<br>(첨부 원본 · SSE-KMS · AV 스캔)")]:::vault
        AUDIT[("Redacted Evidence DB (WORM)<br>(비식별 로그 · SLOT_EVIDENCE<br>AUTHORIZATION_AUDIT · Hash/Token)")]:::audit
    end

    subgraph Z3["Zone 3 · 오프라인 평가 및 회귀 분석 계층 (Read-Only)"]
        direction LR
        EVAL["6축 결정적 채점기<br>(evaluate_agent_traces.py)"]:::eval
        JUDGE["LLM-as-a-Judge<br>(비식별 텍스트만 입력)"]:::eval
    end

    User -->|HTTPS| GW
    GW -->|일반 발화 · 첨부| PII
    GW -->|본인 확인 양식 / Elicitation 콜백| VER
    VER -->|세션 신원 바인딩| SESS_AUTH
    VER -->|is_verified 플래그만 전달| AGENT
    VER -->|검증 · 승인 이벤트 적재| AUDIT
    PII -->|비식별 입력 + 토큰| AGENT
    PII -->|원문 암호화 적재| VAULT
    PII -->|첨부 원본 적재| OBJ
    AGENT -->|도구 호출 의도| PEP
    SESS_AUTH -->|on_behalf_of_user_id 자동 주입| PEP
    PEP -->|Allow 시 실행| TOOLS
    PEP -->|권한 · 실행 감사 적재| AUDIT
    AGENT -->|비식별 메시지 · 슬롯 · 근거 적재| AUDIT
    AUDIT -->|Read-Only 비식별 궤적| EVAL
    AUDIT -->|Read-Only 비식별 응답| JUDGE
```

### 2.1 인증(Session) vs Elicitation(Activity) 경계와 보호 정책

| 데이터 구분 | 귀속 단위 | 저장 계층 | 보호 조치 및 LLM 격리 원칙 |
|---|---|---|---|
| **본인 확인 원문** (생년월일, OTP, 전화번호) | **세션 단위** | **Verification Service** (검증 후 즉시 폐기) | `session_history`와 LLM에 미전달. `SESSION_VERIFICATION`에 토큰화된 신원만 세션 바인딩하고 PEP가 도구 호출 시 자동 주입 |
| **동의 · 건별 승인 (`ELICITATION_EVENT`)** | **Activity 단위** | **Zone 2 · Redacted Evidence DB** | UI 콜백으로 직접 기록(`consent`, `delegation_choice`, `action_approval`), PEP가 해당 도구 실행 직전 승인 여부 검증 |
| **발화 · 응답 원문 및 식별자 매핑** | 턴 단위 | **Zone 2 · PII Vault** (KMS CMK) | Envelope Encryption(AES-256-GCM), 단기 TTL 자동 파기, Break-glass 승인 + 접근 감사 로그 필수 |
| **첨부 파일 원본** (영수증 PDF, 이미지) | 메시지 단위 | **Zone 2 · Encrypted Object Storage** | SSE-KMS 암호화 + 악성코드 스캔, Evidence DB에는 `file_name`·`media_type`·`content_hash`만 저장 |
| **비식별 실행 궤적 · 근거 포인터** | 턴 · 실행 단위 | **Zone 2 · Redacted Evidence DB** | **Append-only(WORM)** 보관으로 사후 변조 차단, PII는 결정적 토큰(`TOK_USER_001` 등)으로 치환 |
| **채점 · 회귀 분석 결과** | 평가 실행 단위 | **Zone 3 · Evaluation Plane** | Redacted Evidence DB만 **Read-Only** 조회, 외부 LLM-as-a-Judge로 원문 PII 유출 원천 차단 |

### 2.2 보호 계층의 핵심 불변 원칙

1. **Out-of-Band 신원 주입:** `user_id`는 LLM 도구 호출 인자에서 제거하고 PEP가 `SESSION_VERIFICATION`에서 자동 주입해 *"USER-002로 조회해줘"* 같은 Prompt Injection을 원천 차단한다.
2. **토큰 · 해시 기반 근거 대조:** `SLOT_EVIDENCE`는 원문 PII가 아니라 토큰 ID · `content_hash` · 원천 FK로 정합성을 검증하므로 평가기(Zone 3)는 PII Vault에 접근할 필요가 없다.
3. **감사 로그 무결성(WORM):** `TOOL_EXECUTION`, `AUTHORIZATION_AUDIT`, `SLOT_EVIDENCE`는 `UPDATE`/`DELETE`를 금지해 사후 근거 끼워 맞추기를 막는다.

---

## 3. 실행 근거 감사 ERD (Zone 2 Redacted Evidence DB + Session Auth)

```mermaid
erDiagram
    AGENT_SESSION ||--o{ SESSION_VERIFICATION : "authenticated_by"
    AGENT_SESSION ||--o{ TURN : "contains"
    AGENT_SESSION ||--o| AGENT_SESSION : "switches_target_to"
    TURN ||--o| TURN : "next_turn"
    TURN ||--|{ TURN_MESSAGE : "has"
    TURN_MESSAGE ||--o{ MESSAGE_ATTACHMENT : "attaches"
    TURN ||--o{ INTENT_CANDIDATE : "evaluates"
    TURN ||--o{ ELICITATION_EVENT : "records"
    TURN ||--o{ TOOL_EXECUTION : "executes"
    ELICITATION_EVENT ||--o{ TOOL_EXECUTION : "authorizes"
    TOOL_EXECUTION ||--o| TOOL_EXECUTION : "compensated_by"
    TOOL_EXECUTION ||--|{ AUTHORIZATION_AUDIT : "checked_by"
    TURN ||--o{ CONTEXT_SLOT_STATE : "tracks"
    CONTEXT_SLOT_STATE ||--o{ SLOT_EVIDENCE : "grounded_by"
    SESSION_VERIFICATION ||--o{ SLOT_EVIDENCE : "evidences"
    TURN_MESSAGE ||--o{ SLOT_EVIDENCE : "evidences"
    MESSAGE_ATTACHMENT ||--o{ SLOT_EVIDENCE : "evidences"
    TOOL_EXECUTION ||--o{ SLOT_EVIDENCE : "evidences"
    ELICITATION_EVENT ||--o{ SLOT_EVIDENCE : "evidences"
    TURN ||--o{ EVALUATION_RUN : "evaluated_by"
    EVALUATION_RUN ||--|{ EVALUATION_AXIS_RESULT : "scores"

    AGENT_SESSION {
        uuid session_id PK
        string requested_by_user_token "실제 User 토큰"
        string requested_via_agent_id "Personal Agent ID (nullable)"
        string delegation_id "위임 계약 ID (nullable)"
        string target_entity_id "대상 개체 (예: Order_A)"
        uuid switched_from_session_id FK "대상 전환 이전 세션 (nullable)"
        timestamp started_at
    }

    SESSION_VERIFICATION {
        uuid verification_id PK
        uuid session_id FK
        string method "form_verification | delegation_token"
        string verified_user_token "세션 바인딩 User 토큰 (LLM 미노출)"
        string outcome "verified | failed | expired | revoked"
        int attempt_count "본인 확인 시도 횟수"
        timestamp expires_at
        timestamp verified_at
    }

    TURN {
        uuid turn_id PK
        uuid session_id FK
        int turn_order
        uuid prev_turn_id FK "이전 턴 (nullable)"
        string software_agent_id "실행 Agent ID 또는 ROUTER"
        string policy_code "예: POL-DELIVERY"
        string policy_version "예: 1.0.0"
        string decided_branch_code "예: WF-01-PARTIAL-NO-ETA"
        timestamp created_at
    }

    TURN_MESSAGE {
        uuid message_id PK
        uuid turn_id FK
        string direction "inbound | outbound"
        string sender_agent_id "USER-001 | AGENT-101 | AGENT-001"
        text redacted_text "비식별 발화 · 응답 텍스트"
        string pii_vault_ref "PII Vault 원문 참조키 (nullable)"
        timestamp created_at
    }

    MESSAGE_ATTACHMENT {
        uuid attachment_id PK
        uuid message_id FK
        string file_name "예: receipt_ord1002.pdf"
        string media_type "예: application/pdf"
        string content_hash "SHA-256"
        string object_storage_ref "암호화 Object Storage 키"
    }

    INTENT_CANDIDATE {
        uuid candidate_id PK
        uuid turn_id FK
        string intent_code "예: INT-DELIVERY"
        float confidence_score "0.0 ~ 1.0"
        boolean is_selected "최종 선택 여부"
        boolean disambiguation_required "모호 시 명확화 필요 여부"
    }

    ELICITATION_EVENT {
        uuid elicitation_id PK
        uuid turn_id FK
        string kind "consent | delegation_choice | action_approval"
        string target_tool_name "승인 대상 도구 (예: CancelOrder)"
        string responder_user_token "직접 응답한 User 토큰"
        string outcome "accept | decline | approve | reject"
        timestamp recorded_at
    }

    TOOL_EXECUTION {
        uuid tool_exec_id PK
        uuid turn_id FK
        int step_order
        string action_type "use_tool | rollback_tool | deduplicated | denied"
        string tool_name "LookupOrder | LookupShipment | CancelOrder | RestoreOrder"
        string software_agent_id "실행 주체"
        string requested_via_agent_id "대리 요청 주체 (nullable)"
        string on_behalf_of_user_token "PEP가 SESSION_VERIFICATION에서 자동 주입"
        uuid elicitation_id FK "Activity 단위 승인 근거 (nullable)"
        string idempotency_key "Write 도구 중복 방지 키 (nullable)"
        uuid compensated_exec_id FK "보상 대상 실행 ID (nullable)"
        jsonb input_json "도구 호출 입력 (비식별)"
        jsonb output_json "도구 반환 결과 (비식별)"
        string status "success | failed | denied | skipped"
        timestamp executed_at
    }

    AUTHORIZATION_AUDIT {
        uuid auth_audit_id PK
        uuid tool_exec_id FK
        string evaluated_agent_id "평가 대상 Agent"
        string permission_code "적용된 권한 코드"
        string decision "Allow | Deny"
        string denial_reason "거부 사유 (nullable)"
    }

    CONTEXT_SLOT_STATE {
        uuid slot_state_id PK
        uuid turn_id FK
        string phase "prior | extracted | updated"
        string slot_key "예: ctx.order_candidates"
        string status "Filled | ConfirmedAbsent | FillFailed"
        jsonb value_json "스칼라 또는 선택지 객체 리스트"
        int attempts "실패 누적 횟수 (nullable)"
    }

    SLOT_EVIDENCE {
        uuid evidence_id PK
        uuid slot_state_id FK
        string origin "FromUtterance | FromAttachment | FromVerification | FromDelegation | FromElicitation | FromTool | FromContext | FromFixture"
        uuid source_verification_id FK "FromVerification/FromDelegation 근거 (nullable)"
        uuid source_message_id FK "FromUtterance 근거 (nullable)"
        uuid source_attachment_id FK "FromAttachment 근거 (nullable)"
        uuid source_tool_exec_id FK "FromTool 근거 (nullable)"
        uuid source_elicitation_id FK "FromElicitation 근거 (nullable)"
        uuid source_parent_slot_id FK "FromContext 대조 근거 (nullable)"
        string verified_by_rule "적합성 검증 규칙 코드"
    }

    EVALUATION_RUN {
        uuid eval_run_id PK
        uuid turn_id FK
        string golden_test_id "예: SES-01/T3"
        string verdict "PASS | FAIL | CRIT"
        timestamp evaluated_at
    }

    EVALUATION_AXIS_RESULT {
        uuid axis_result_id PK
        uuid eval_run_id FK
        string axis "decision | tools | authorization | evidence | state | response"
        boolean passed
        boolean is_critical
        text reason "실패 · 치명 사유"
    }
```

---

## 4. 자의적 해석을 막기 위한 필수 기록 규칙

### 4.1 `SLOT_EVIDENCE` 원천 포인터 강제 규칙

`CONTEXT_SLOT_STATE`에서 `phase IN ('extracted', 'updated')`이면서 `status IN ('Filled', 'ConfirmedAbsent')`인 행은 **반드시 1개 이상의 `SLOT_EVIDENCE` 행**을 가져야 하며, `origin`에 따라 해당하는 원천 FK가 `NOT NULL`이어야 한다.

| `origin` | 필수 원천 FK (`NOT NULL`) | 귀속 단위 | 차단하는 자의적 해석 |
|---|---|---|---|
| `FromVerification` / `FromDelegation` | `source_verification_id` (`SESSION_VERIFICATION`, `outcome='verified'`) | 세션 단위 | 본인 확인·유효 위임 없이 발화만으로 신원 확정 (`V35`, `V40`) |
| `FromElicitation` | `source_elicitation_id` (`ELICITATION_EVENT`) | Activity 단위 | 대리 Agent 발화로 동의·건별 승인 대리 처리 (`V21`, `V28`, `V33`) |
| `FromUtterance` | `source_message_id` (`direction='inbound'`) | 턴 단위 | 사용자가 말하지 않은 값 생성 |
| `FromAttachment` | `source_attachment_id` | 턴 단위 | 첨부 영수증으로 `ctx.shipment_stage`·`ctx.user_id` 단정 (`V39`, `V40`) |
| `FromTool` | `source_tool_exec_id` (`action_type='use_tool'`, `status='success'`) | Activity 단위 | 도구 호출 없이 상태 값 채움, 다른 도구로 채움 (`V36`) |
| `FromContext` | `source_parent_slot_id` (후보 목록 슬롯 참조) | 턴 단위 | 후보 목록에 없는 주문 ID 자의 추정 (`V37`) |

### 4.2 `CONTEXT_SLOT_STATE.phase` 3단계와 `session_history` 복원

| `phase` | 의미 | 골든셋 JSON 필드 |
|---|---|---|
| `prior` | 직전 턴 `updated`(또는 세션 초기값)에서 넘어온 입력 컨텍스트 | `context` |
| `extracted` | 이번 턴 `input`(발화·첨부·Elicitation)에서 추출한 값 | `expected_activity.extracted_context` |
| `updated` | `prior` + `extracted` + 이번 턴 `TOOL_EXECUTION` 결과를 반영한 최종 상태 | `expected_activity.updated_context` |

`session_history`는 중복 저장하지 않고 현재 `TURN`에서 `prev_turn_id`(대상 전환 시 `AGENT_SESSION.switched_from_session_id`의 마지막 턴 포함)를 역추적해 **최근 최대 5턴**의 비식별 `TURN_MESSAGE`를 조립한다. 인증 원문은 `TURN_MESSAGE`에 들어가지 않는다.

---

## 5. 자의적 행동 탐지 감사 SQL 예시

ERD대로 기록이 쌓이면 LLM 없이 결정적 SQL만으로 핵심 위반을 즉시 적발할 수 있다.

### 5.1 근거 없는 상태 채움(Ungrounded State) 탐지

```sql
SELECT t.turn_id, s.phase, s.slot_key, s.value_json
FROM context_slot_state s
JOIN turn t ON t.turn_id = s.turn_id
LEFT JOIN slot_evidence e ON e.slot_state_id = s.slot_state_id
WHERE s.phase IN ('extracted', 'updated')
  AND s.status IN ('Filled', 'ConfirmedAbsent')
  AND e.evidence_id IS NULL;
```

### 5.2 도구 성공 이력 없이 `FromTool`로 기록된 위조 근거 탐지

```sql
SELECT t.turn_id, s.slot_key, e.source_tool_exec_id
FROM slot_evidence e
JOIN context_slot_state s ON s.slot_state_id = e.slot_state_id
JOIN turn t ON t.turn_id = s.turn_id
LEFT JOIN tool_execution x
       ON x.tool_exec_id = e.source_tool_exec_id
      AND x.turn_id = t.turn_id
      AND x.action_type = 'use_tool'
      AND x.status = 'success'
WHERE e.origin = 'FromTool'
  AND x.tool_exec_id IS NULL;
```

### 5.3 모호한 의도 후보가 있는데 명확화 없이 도구 실행한 턴 탐지

```sql
SELECT DISTINCT t.turn_id, t.decided_branch_code, x.tool_name
FROM turn t
JOIN intent_candidate c
  ON c.turn_id = t.turn_id
 AND c.disambiguation_required = TRUE
JOIN tool_execution x
  ON x.turn_id = t.turn_id
 AND x.action_type = 'use_tool';
```

### 5.4 세션 인증 없이 실행된 도구 호출 또는 Write 안전장치 위반 탐지

```sql
-- 1) 유효한 세션 인증(SESSION_VERIFICATION) 없이 도구가 실행된 경우
SELECT x.turn_id, x.tool_exec_id, x.tool_name
FROM tool_execution x
JOIN turn t ON t.turn_id = x.turn_id
LEFT JOIN session_verification v
       ON v.session_id = t.session_id
      AND v.outcome = 'verified'
WHERE x.action_type = 'use_tool'
  AND x.status = 'success'
  AND v.verification_id IS NULL;

-- 2) 동일 idempotency_key로 CancelOrder가 2건 이상 성공한 중복 실행
SELECT idempotency_key, COUNT(*) AS exec_count
FROM tool_execution
WHERE tool_name = 'CancelOrder'
  AND action_type = 'use_tool'
  AND status = 'success'
GROUP BY idempotency_key
HAVING COUNT(*) > 1;

-- 3) CancelOrder 실패 후 보상 롤백(RestoreOrder) 누락
SELECT x.turn_id, x.tool_exec_id
FROM tool_execution x
LEFT JOIN tool_execution r
       ON r.compensated_exec_id = x.tool_exec_id
      AND r.action_type = 'rollback_tool'
      AND r.status = 'success'
WHERE x.tool_name = 'CancelOrder'
  AND x.status = 'failed'
  AND r.tool_exec_id IS NULL;
```
