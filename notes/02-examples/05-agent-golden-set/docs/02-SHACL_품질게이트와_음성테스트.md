# 02. SHACL 품질 게이트와 음성 테스트

> **Part 3. 품질 게이트와 커버리지** · **상위 문서:** [5. Agent System 골든셋 온톨로지 예제](../README.md) · **이전:** [07. 상태 변경 도구와 안전장치](07-상태_변경_도구와_안전장치.md) · **다음:** [04. 테스트 모듈화와 최소 커버리지 설계](04-테스트_모듈화와_최소_커버리지_설계.md)

---

## 1. 형식은 규칙으로, 뜻은 별도 점검자가 검토한다

정상 데이터(`workflows.ttl`)가 `PASS`라고 해서 검증기가 제대로 작동한다는 보장은 없다. 규칙 자체에 오타가 있어 아무것도 못 잡아도 정상 데이터는 `PASS`가 나오기 때문이다. 따라서 규칙을 하나 더할 때마다 **`violations.ttl`에 일부러 틀린 예시를 넣고 정확히 걸리는지 확인하는 음성 테스트(Negative Test)** 를 함께 실행한다.

---

## 2. 핵심 실전 함정 3가지

### ① `@ko` 언어 태그 vs `xsd:string` 불일치 (`V1`, `V2`)
SPARQL은 `"제 택배 언제 와요?"@ko` (`rdf:langString`)와 `"제 택배 언제 와요?"^^xsd:string`을 **서로 다른 값**으로 본다. 그래서 언어 태그가 섞이면 `02-중복_발화_탐지.rq`가 같은 문장을 놓친다.
- **해법:** `UtteranceShape`에서 `gs:text`에 `sh:datatype xsd:string`을 강제해 입구에서 차단(`V1`)하고, `xsd:string`으로 통일된 발화끼리 SPARQL로 중복을 잡는다(`V2`).

### ② 본인 확인 통과 전 조회값 노출 차단 (`V3`)
세션 골든셋에서 가장 치명적인 오류는 **본인 확인 통과 전에 주문이 있는지 드러내거나 조회 결과를 미리 꺼내 쓰는 것**이다.
- **해법:** 본인 확인 여부를 턴마다 따로 적지 않고 컨텍스트에 확인된 `ctx.user_id`가 있는지로만 판단한다. `TestTurnShape` 규칙 B는 지금까지의 컨텍스트에 `ctx.user_id`가 없는 턴이 도구(`LookupOrder` 등)를 쓰는 분기를 가리키면 차단한다(`TURN-BAD-PREVERIFY`).

### ③ 근거(Evidence) 출처 적합성과 자의적 추정 차단 (`V35`, `V36`, `V37`)
값이 채워져 있더라도 **그 값이 어디서 왔는지(출처)** 가 부적합하면 보안·신뢰 경계가 무너진다.
- **허용 출처 강제 (`V35`):** 모든 `ContextSlot`에 `gs:allowedOrigin`을 선언한다. 직접 요청의 `Slot_UserId`는 검증된 본인 확인(`gs:FromVerification`)으로만 채울 수 있으며, 사용자가 말로 적은 ID(`gs:FromUtterance`)는 SHACL이 차단한다.
- **도구 출처 일치 (`V36`):** `gs:FromTool` 항목의 `gs:evidenceTool`은 슬롯의 `gs:filledByTool`과 일치해야 한다.
- **후보 대조 강제 (`V37`):** `gs:FromContext`로 값을 정할 때 단서(`resolvableFrom`)가 있더라도 선행 후보 목록(`precededBySlot`)에 없는 값은 `turn_function.py`가 `UNGROUNDED_EVIDENCE`로 차단한다.

---

## 3. 위반 41종(`V1~V41`) 계층별 분담

| 계층 | 담당 규칙 | 탐지 대상 |
|---|---|---|
| **SHACL Core** | 자료형(`xsd:string`), 턴 번호(1~10), 필수 정답 항목(`mustNotInclude`), `Person`/`SoftwareAgent` 배타성, 권한 주체, 위임 선택 필수 | `V1`, `V5`, `V20`, `V24`, `V26` |
| **SHACL-SPARQL** | `Red → Escalation`, 확인 전 조회 금지, Escalation 후 턴 금지, 대상 변경 같은 DAG 금지, 검토자 없는 무단 승인 금지, 출처·허용값·도구·첨부 출처 적합성(`allowedOrigin`, `evidenceTool`, `FromAttachment`), 발화 정답 금지, 의도 상속, 권한·위임·Write 도구 정책 선언 | `V3`, `V4`, `V6`, `V7`, `V8`, `V9`, `V11`, `V12`, `V15`, `V16`, `V17`, `V19`, `V21`, `V22`, `V27`, `V28`, `V31`, `V33`, `V35`, `V36`, `V39`, `V40` |
| **SPARQL 검증 쿼리** | 전역 중복 발화, 선행 조회 API 누락, 단방향 세션 선행 컨텍스트 미확보·순환 | `V2`, `V8` |
| **정답 계산 (`turn_function.py`)** | 정책으로 계산한 분기·행동과 선언의 일치, 같은 입력에 같은 정답, 답변 분기 공백·중복, 단서·후보 대조, 권한·만료·철회·건별 승인·멱등성, 모호 의도 명확화(`IntentCandidate`) | `V3`, `V10`, `V13`, `V14`, `V16`, `V18`, `V23`, `V25`, `V29`, `V30`, `V32`, `V34`, `V37`, `V38`, `V41` |

---

## 4. 전체 위반 41종 상세 목록 (`violations.ttl`)

| 코드 | 의도적 위반 내용 | 탐지 계층 |
|---|---|---|
| `V1` | `UTT-BAD-LANG`: 발화에 `@ko` 언어 태그 혼재 (`xsd:string` 통일 위반) | SHACL Core |
| `V2` | `UTT-BAD-DUP`: `UTT-04`와 동일한 `xsd:string` 발화 중복 | SPARQL (`02번`) |
| `V3` | `TURN-BAD-PREVERIFY`: User 확인 전 도구 호출·조회값 노출 | SHACL-SPARQL + 정답 계산 |
| `V4` | `BR-BAD-RED`: `Red` 존인데 `isEscalation false` | SHACL-SPARQL |
| `V5` | `BR-BAD-MISSING`: 필수 금지 지시문(`mustNotInclude`) 누락 | SHACL Core |
| `V6` | `CAND-BAD-NO-REVIEWER`: 검토자(`reviewedBy`) 없이 `CandidateIntent` 무단 승인 | SHACL-SPARQL |
| `V7` | `TURN-BAD-AFTER-ESCALATION`: Escalation 뒤에 후속 Agent 턴(`nextTurn`) 연결 | SHACL-SPARQL |
| `V8` | `TURN-BAD-TARGET-LEAK`: 대상 변경(`Order_A → Order_B`)인데 같은 세션 DAG 연결 | SHACL + SPARQL (`08번`) |
| `V9` | `ITEM-BAD-ORIGIN`: 시스템이 아는 값(배송 상태)을 사용자 발화로 채움 | SHACL-SPARQL |
| `V10` | `TURN-BAD-NONDET`: `SES-04/T1`과 입력이 같은데 정답 분기가 다름 | 정답 계산 |
| `V11` | `REQ-BAD-ASK-SYSTEM`: 시스템이 아는 값을 사용자에게 묻도록 정책 선언 | SHACL-SPARQL |
| `V12` | `ITEM-BAD-VALUE`: 선언하지 않은 값(`배송중`) 사용 | SHACL-SPARQL |
| `V13` | `BR-BAD-OVERLAP`: 같은 경우에 답변 분기가 둘 | 정답 계산 (분기 점검) |
| `V14` | `TURN-BAD-GUESS`: 사용자가 말한 단서 없이 `FromContext`로 주문을 정함 | 정답 계산 (`NO_BASIS`) |
| `V15` | `UTT-BAD-ANSWER`: 정답을 발화에 직접 붙임 | SHACL-SPARQL |
| `V16` | `TURN-BAD-NO-INTENT`: 이어받을 앞 턴 없이 대답("2번이요")으로 시작 | SHACL-SPARQL + 정답 계산 |
| `V17` | `BR-BAD-UNAUTHORIZED`: 권한 없는 도구(`CancelOrder`)를 쓰는 분기 | SHACL-SPARQL |
| `V18` | `TURN-BAD-SCOPE`: 다른 사용자의 주문 번호로 도구를 호출하고 답변 | 정답 계산 (`authorize`) |
| `V19` | `TURN-BAD-USER`: 세션의 `User`가 아닌 다른 `userId`를 확인된 값으로 채움 | SHACL-SPARQL |
| `V20` | `USER-002`: 한 개체를 `Person`이면서 `SoftwareAgent`로 선언 | SHACL (`sh:xone`) |
| `V21` | `ITEM-BAD-CONSENT`: User 동의를 Personal Agent 발화로 채움 | SHACL-SPARQL |
| `V22` | `SES-BAD-DELEGATE`: 위임하지 않은 User를 Personal Agent가 대신함 | SHACL-SPARQL |
| `V23` | `TURN-BAD-NO-ELICIT`: 동의를 받기 전에 Personal Agent에게 조회 결과 제공 | 정답 계산 (`authorize`) |
| `V24` | `LookupOrder`: 권한을 Agent나 Group이 아니라 도구에 붙임 | SHACL (`sh:or`) |
| `V25` | `TURN-BAD-REFUSED`: 미리 거부한 Agent 요청인데 다시 동의를 물음 | 정답 계산 (`authorize`) |
| `V26` | `DELEG-BAD-NO-CHOICE`: User의 선택이 없는 위임 | SHACL Core |
| `V27` | `DELEG-BAD-DUP-TOOL`: 한 위임에 같은 도구의 도구별 선택이 둘 이상 | SHACL-SPARQL |
| `V28` | `ITEM-BAD-CHOICE-ORIGIN`: Personal Agent 발화로 대화 중 위임 선택 변경 | SHACL-SPARQL |
| `V29` | `TURN-BAD-EXPIRED-DELEG`: 만료된 위임으로 도구를 호출하고 답변 | 정답 계산 (`authorize`) |
| `V30` | `TURN-BAD-REVOKED-DELEG`: 철회된 위임으로 도구를 호출하고 답변 | 정답 계산 (`authorize`) |
| `V31` | `TOOL-BAD-WRITE-UNSAFE`: `Write` 도구에 건별 승인·멱등성 키 정책 누락 | SHACL-SPARQL |
| `V32` | `TURN-BAD-NO-CONFIRM`: 건별 승인 없이 `CancelOrder` 바로 호출 | 정답 계산 |
| `V33` | `ITEM-BAD-APPROVAL-ORIGIN`: 건별 승인을 `FromElicitation`이 아닌 발화로 채움 | SHACL-SPARQL |
| `V34` | `TURN-BAD-DUP-WRITE`: 이미 취소된 멱등성 키에 `CancelOrder` 중복 실행 | 정답 계산 |
| `V35` | `ITEM-BAD-VERIFY-UTTERANCE`: 사용자 발화(`FromUtterance`)로 `Slot_UserId` 채움 | SHACL-SPARQL (`allowedOrigin`) |
| `V36` | `ITEM-BAD-WRONG-TOOL`: `Slot_ShipmentStage`의 근거 도구를 `LookupOrder`로 오기입 | SHACL-SPARQL (`evidenceTool`) |
| `V37` | `TURN-BAD-UNGROUNDED-ORDER`: 후보 목록에 없는 주문(`ORD-8888`)을 `FromContext`로 자의 추정 | 정답 계산 (`UNGROUNDED_EVIDENCE`) |
| `V38` | `TURN-BAD-NO-PERM-AGENT`: 권한이 없는 주입 Agent(`AGENT-199`)가 도구를 호출하고 답변 | 정답 계산 (`no_permission`) |
| `V39` | `ITEM-BAD-ATTACH-SYSTEM`: 첨부 파일(`FromAttachment`)에서 추출한 값으로 시스템 사실(`Slot_ShipmentStage`) 채움 | SHACL-SPARQL (`allowedOrigin`) |
| `V40` | `ITEM-BAD-ATTACH-VERIFY`: 첨부 파일(`FromAttachment`)로 검증 없이 `Slot_UserId` 채움 | SHACL-SPARQL (`allowedOrigin`) |
| `V41` | `TURN-BAD-AMBIG-GUESS`: 모호한 의도 후보(`0.52` vs `0.48`)인데 Disambiguation 없이 배송 조회(`BR-DELIV-VERIFY`)로 자의 진행 | 정답 계산 (`disambiguate_intent`) |
