"""
f(질문, 컨텍스트, 정책) -> (기대 답변 분기, 기대 행동, 갱신된 컨텍스트)

컨텍스트는 state(key:value)와 SessionHistory(session_history, 선택) 두 가지다.
판단은 state로 하고, SessionHistory는 멀티턴 대화에서 발화를 해석하는 데(의도 상속, "2번이요"가 가리키는 주문) 쓴다.
SessionHistory가 없거나 비어 있으면 단일 턴(Single-turn) 실행이다.
정책에는 필요한 슬롯이 있고, 권한은 Agent(Person · SoftwareAgent)나 Group에 붙어 있다.

도구 하나를 부르려면 요청에 관여한 Agent가 모두 허용돼야 한다.
  - 실행하는 SoftwareAgent (Support Agent)
  - 대신 요청한 SoftwareAgent (Personal Agent). User가 직접 요청했으면 없다
  - 요청의 주인인 User. 본인 확인이나 위임 검증을 통과한 userId로만 안다
Agent마다 자기 권한과 Group 권한을 합쳐 보고, 금지가 허용보다 우선하며, 선언이 없으면 금지이다.

정본 TTL에 선언된 정책과 슬롯만 읽어 턴의 정답을 계산한다. 골든셋에 적힌 정답과 비교하는 데 쓴다.

판단 순서:
  1) 요청을 끝내는 데 필요한 도구(goalTool)의 권한이 없으면 바로 Escalation
  2) 필수 슬롯을 선후 관계 순서로 본다. 컨텍스트에 있으면 넘어가고, 이번 발화에 있으면 그 값으로 채운다
  3) 그래도 비어 있으면
     - 사용자만 아는 값: 묻고 턴을 끝낸다 (한도까지 실패했으면 failedBranch)
       Personal Agent를 거쳤는데 userId가 없으면 묻지 않고 undelegatedBranch
     - 시스템이 아는 값: 권한을 확인한 뒤(authorize) 조회하고 계속한다 (조회했는데 없으면 absentBranch, 실패하면 failedBranch)
       다른 Agent가 대신 요청했으면 User가 위임에 정한 선택을 따른다.
       물어보기면 User에게 묻고 턴을 끝내며(elicitBranch), 동의하지 않았거나 미리 거부했으면 noConsentBranch
  4) 필수 슬롯이 다 차면 조건이 맞는 답변 분기를 고른다
선택 슬롯은 묻지도, 따로 조회하지도 않는다. 발화에 있거나 함께 조회됐을 때만 쓴다.
사용자가 먼저 말한 선택 값은 묻고 끝나는 턴에서도 컨텍스트에 남겨 다음 턴에 쓴다.
"""
from __future__ import annotations

import itertools
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import NamedTuple

from rdflib import Graph, Namespace, URIRef

GS = Namespace("https://example.org/ontology/golden-set#")
PROV = Namespace("http://www.w3.org/ns/prov#")


class GoldenError(ValueError):
    """골든셋 선언만으로는 정답을 하나로 정할 수 없는 경우."""


class Item(NamedTuple):
    status: str
    value: str
    attempts: int
    origin: str


Context = dict[URIRef, Item]


@dataclass
class Result:
    branch: URIRef
    actions: list[str]
    context: Context
    unused: list[URIRef] = field(default_factory=list)
    steps: list[dict] = field(default_factory=list)


def name(node) -> str:
    return str(node).replace("#", "/").rsplit("/", 1)[-1]


def software_agent_id(g: Graph, policy: URIRef) -> str:
    return str(g.value(g.value(policy, GS.executedBy), GS.softwareAgentId))


def verified_user_id(g: Graph, context: Context) -> str | None:
    """본인 확인이나 위임 검증을 통과한 userId. 확인 전이거나 실패했으면 None."""
    return next((i.value for s, i in context.items() if i.status == "Filled" and is_true(g, s, GS.identifiesUser)), None)


def slot_key(g: Graph, slot: URIRef) -> str:
    return str(g.value(slot, GS.slotKey))


def read_items(g: Graph, subject: URIRef, prop: URIRef) -> Context:
    items: Context = {}
    for node in g.objects(subject, prop):
        slot = g.value(node, GS.onSlot)
        if slot in items:
            raise GoldenError(f"DUPLICATE_SLOT {slot_key(g, slot)}")
        items[slot] = Item(
            name(g.value(node, GS.slotStatus)),
            str(g.value(node, GS.slotValue) or ""),
            int(g.value(node, GS.attemptCount) or 0),
            name(g.value(node, GS.contextOrigin)),
        )
    return items


def utterance_of(g: Graph, turn: URIRef) -> URIRef | None:
    """턴의 발화(Utterance). 직접 usesUtterance 또는 Message/hasUtterance에서 읽는다."""
    utt = g.value(turn, GS.usesUtterance)
    if utt is not None:
        return utt
    msg = g.value(turn, GS.hasMessage)
    return g.value(msg, GS.hasUtterance) if msg is not None else None


def attachments_of(g: Graph, turn: URIRef) -> list[dict[str, str]]:
    """턴의 Message에 첨부된 산출물(Artifact) 목록."""
    msg = g.value(turn, GS.hasMessage)
    if msg is None:
        return []
    return sorted(
        [{"name": str(g.value(a, GS.artifactName)), "media_type": str(g.value(a, GS.mediaType))} for a in g.objects(msg, GS.hasAttachment)],
        key=lambda x: x["name"],
    )


INTENT_AMBIGUITY_MARGIN = 0.15


def intent_candidates_of(g: Graph, turn: URIRef) -> list[tuple[float, URIRef]]:
    """턴에 선언된 런타임 의도 후보 목록을 점수 내림차순으로 돌려준다."""
    cands = [
        (float(g.value(c, GS.candidateScore)), g.value(c, GS.candidateIntent))
        for c in g.objects(turn, GS.hasIntentCandidate)
    ]
    return sorted(cands, key=lambda x: (-x[0], name(x[1])))


def is_ambiguous_intent(g: Graph, turn: URIRef) -> bool:
    cands = intent_candidates_of(g, turn)
    return len(cands) >= 2 and (cands[0][0] - cands[1][0]) < INTENT_AMBIGUITY_MARGIN


def disambiguation_branch(g: Graph) -> URIRef | None:
    return next((b for b in g.subjects(GS.isDisambiguation, None) if is_true(g, b, GS.isDisambiguation)), None)


def intent_of(g: Graph, turn: URIRef) -> URIRef:
    """발화에 의도가 없으면(대화 중 대답) 앞 턴의 의도를 이어받는다."""
    seen: set[URIRef] = set()
    while turn is not None and turn not in seen:
        seen.add(turn)
        utt = utterance_of(g, turn)
        intent = g.value(utt, GS.hasIntent) if utt is not None else None
        if intent is not None:
            return intent
        cands = intent_candidates_of(g, turn)
        if cands and not is_ambiguous_intent(g, turn):
            return cands[0][1]
        turn = g.value(None, GS.nextTurn, turn)
    raise GoldenError("NO_INTENT 의도를 이어받을 앞 턴이 없다")


def policy_of(g: Graph, turn: URIRef) -> URIRef:
    intent = intent_of(g, turn)
    policies = list(g.subjects(GS.forIntent, intent))
    if len(policies) != 1:
        raise GoldenError(f"POLICY_COUNT {len(policies)}")
    return policies[0]


def ordered_requirements(g: Graph, policy: URIRef) -> list[URIRef]:
    """필수 슬롯을 선후 관계 순서로 놓고, 선택 슬롯을 그 뒤에 둔다."""
    reqs = sorted(g.objects(policy, GS.hasRequirement), key=lambda r: slot_key(g, g.value(r, GS.onSlot)))
    pending = [r for r in reqs if g.value(r, GS.isRequired).toPython()]
    optional = [r for r in reqs if r not in pending]
    done: set[URIRef] = set()
    ordered: list[URIRef] = []
    while pending:
        ready = next((r for r in pending if set(g.objects(g.value(r, GS.onSlot), GS.precededBySlot)) <= done), None)
        if ready is None:
            raise GoldenError("SLOT_ORDER 필수 슬롯의 선행 슬롯이 정책에 없거나 순환한다")
        pending.remove(ready)
        done.add(g.value(ready, GS.onSlot))
        ordered.append(ready)
    return ordered + optional


def matches(g: Graph, branch: URIRef, context: Context) -> bool:
    for cond in g.objects(branch, GS.hasCondition):
        item = context.get(g.value(cond, GS.onSlot))
        want_value, want_status = g.value(cond, GS.slotValue), g.value(cond, GS.slotStatus)
        if item is None:
            return False
        if want_value is not None and (item.status != "Filled" or item.value != str(want_value)):
            return False
        if want_status is not None and item.status != name(want_status):
            return False
    return True


def is_true(g: Graph, subject: URIRef, prop: URIRef) -> bool:
    value = g.value(subject, prop)
    return value is not None and bool(value.toPython())


def permissions(g: Graph, agent: URIRef, tool: URIRef) -> tuple[list[URIRef], list[URIRef]]:
    """Agent에 직접 붙은 권한과 Group에서 받은 권한 중 이 도구에 대한 (허용, 금지)."""
    holders = [agent, *g.objects(agent, GS.memberOf)]
    found = {p for h in holders for p in g.objects(h, GS.hasPermission) if (p, GS.onTool, tool) in g}
    return ([p for p in found if g.value(p, GS.decision) == GS.Allow], [p for p in found if g.value(p, GS.decision) == GS.Deny])


def user_node(g: Graph, user_id: str) -> URIRef:
    user = next((u for u, i in g.subject_objects(GS.userId) if str(i) == user_id), None)
    if user is None:
        raise GoldenError(f"UNKNOWN_USER {user_id}")
    return user


def delegation_node(g: Graph, via: URIRef, user: URIRef) -> URIRef | None:
    delegs = [d for d in g.objects(via, PROV.qualifiedDelegation) if (d, PROV.agent, user) in g]
    return delegs[0] if len(delegs) == 1 else None


def delegation_status_error(g: Graph, via: URIRef, user: URIRef, session_ts: str | None = None) -> str | None:
    """위임이 없거나 철회되었거나 만료되었으면 사유를 돌려준다."""
    d = delegation_node(g, via, user)
    if d is None:
        return "delegation_missing"
    if g.value(d, GS.delegationStatus) == GS.Revoked:
        return "delegation_revoked"
    exp = g.value(d, GS.expiresAt)
    if exp is not None and session_ts is not None:
        exp_dt = datetime.fromisoformat(str(exp).replace("Z", "+00:00"))
        ses_dt = datetime.fromisoformat(str(session_ts).replace("Z", "+00:00"))
        if ses_dt > exp_dt:
            return "delegation_expired"
    return None


def delegation_choice(
    g: Graph,
    via: URIRef,
    user: URIRef,
    tool: URIRef | None = None,
    context: Context | None = None,
) -> str:
    """User가 이 Agent와의 위임에 정한 선택.

    우선순위:
      1) 대화 중 User가 Elicitation으로 변경한 선택 (updatesDelegationChoice)
      2) 도구별 선택 (hasToolChoice)
      3) 위임 기본 선택 (delegationChoice)
    선택이 없거나 여러 개거나 모르는 값이면 가장 안전한 물어보기로 본다.
    """
    if context is not None:
        updated = next(
            (i.value for s, i in context.items() if i.status == "Filled" and is_true(g, s, GS.updatesDelegationChoice)),
            None,
        )
        if updated in ("AskUser", "PreApproved", "Refused"):
            return updated
    d = delegation_node(g, via, user)
    if d is not None and tool is not None:
        overrides = [
            name(c)
            for ov in g.objects(d, GS.hasToolChoice)
            if (ov, GS.onTool, tool) in g
            for c in g.objects(ov, GS.delegationChoice)
        ]
        if len(overrides) == 1 and overrides[0] in ("AskUser", "PreApproved", "Refused"):
            return overrides[0]
    choices = [
        name(c) for deg in g.objects(via, PROV.qualifiedDelegation) if (deg, PROV.agent, user) in g
        for c in g.objects(deg, GS.delegationChoice)
    ]
    return choices[0] if len(choices) == 1 and choices[0] in ("PreApproved", "Refused") else "AskUser"


def consent_item(g: Graph, context: Context) -> Item | None:
    return next((i for s, i in context.items() if is_true(g, s, GS.recordsConsent)), None)


def action_approval_item(g: Graph, context: Context) -> Item | None:
    return next((i for s, i in context.items() if is_true(g, s, GS.recordsActionApproval)), None)


def idempotency_slot(g: Graph) -> URIRef | None:
    return next((s for s in g.subjects(GS.recordsIdempotencyKey, None) if is_true(g, s, GS.recordsIdempotencyKey)), None)


def make_idempotency_key(user_id: str, tool_name: str, given: dict[str, str]) -> str:
    parts = [given[k] for k in sorted(given)]
    return f"idem:{user_id}:{tool_name}:{':'.join(parts)}"


def authorize(
    g: Graph,
    software_agent: URIRef,
    via: URIRef | None,
    tool: URIRef,
    inputs: list[URIRef],
    context: Context,
    session_ts: str | None = None,
) -> str | None:
    """도구를 불러도 되면 None, 아니면 사유. 관여한 Agent를 실행자 -> 대신 요청한 Agent -> User 순서로 본다."""
    def unmet(perm: URIRef) -> str | None:
        """허용에 붙은 조건 중 충족하지 못한 것."""
        choice = None
        if via is not None and is_true(g, perm, GS.followsDelegationChoice):
            user = user_node(g, verified_user_id(g, context))
            if (status_err := delegation_status_error(g, via, user, session_ts)) is not None:
                return status_err
            choice = delegation_choice(g, via, user, tool=tool, context=context)
        if choice == "Refused":
            return "delegation_refused"
        if choice == "AskUser":
            consent = consent_item(g, context)
            if consent is None or consent.status != "Filled":
                return "elicitation_required"
            if consent.value != "accept":
                return "elicitation_declined"
        checked, within = g.value(perm, GS.checksInput), g.value(perm, GS.inputWithin)
        if checked in inputs and context[checked].value not in re.split(r"[^\w-]+", context[within].value):
            return f"resource_out_of_scope:{slot_key(g, checked)}"
        return None

    def check(agent: URIRef) -> str | None:
        agent_id = g.value(agent, GS.userId) or g.value(agent, GS.softwareAgentId)
        allows, denies = permissions(g, agent, tool)
        if denies:
            return f"explicit_deny:{agent_id}"
        if not allows:
            return f"no_permission:{agent_id}"
        reasons = [unmet(p) for p in allows]
        return None if None in reasons else sorted(reasons)[0]

    for agent in (software_agent, via):
        if agent is not None and (reason := check(agent)) is not None:
            return reason
    user_id = verified_user_id(g, context)
    if user_id is None:
        return "user_not_identified"
    return check(user_node(g, user_id))


def f(
    g: Graph,
    said: Context,
    received: Context,
    lookups: Context,
    policy: URIRef,
    via: URIRef | None = None,
    session_ts: str | None = None,
) -> Result:
    """said: 발화에서 읽었거나 앞에서 확보한 값으로 정한 값. received + lookups: 컨텍스트(넘겨받은 값과 이번 턴의 조회 결과). via: User를 대신해 요청한 Personal Agent."""
    context = dict(received)
    actions: list[str] = []
    trace: list[dict] = []
    rejected: set[URIRef] = set()

    def finish(branch: URIRef, ask: str | None = None, step: str = "ask_user") -> Result:
        order = [a for i, a in enumerate(actions) if i == 0 or actions[i - 1] != a]
        if ask:
            order.append(ask)
            trace.append({"step": step, "action": ask})
        if (branch, GS.isEscalation, None) in g and g.value(branch, GS.isEscalation).toPython():
            order.append("escalate")
            trace.append({"step": "escalate"})
        elif not ask:
            order = order or ["answer"]
            trace.append({"step": "answer", "branch": str(g.value(branch, GS.branchCode))})
        unused = [s for s in {**said, **lookups} if s not in rejected and (s not in context or context[s] not in (said.get(s), lookups.get(s)))]
        return Result(branch, order, context, unused, trace)

    escalation = g.value(policy, GS.escalationBranch)
    software_agent = g.value(policy, GS.executedBy)

    def principals() -> dict[str, str | None]:
        """누가 부르고, 누가 대신 요청했고, 누구를 위한 것인지. 호출과 거부 기록에 함께 남긴다."""
        return {"software_agent_id": software_agent_id(g, policy), "requested_via": str(g.value(via, GS.softwareAgentId)) if via else None, "on_behalf_of": verified_user_id(g, context)}

    if escalation is not None:
        goal = g.value(policy, GS.goalTool)
        denied = authorize(g, software_agent, via, goal, [], context, session_ts=session_ts) if goal is not None else None
        if denied is None:
            raise GoldenError("ESCALATION_WITHOUT_DENIAL 금지된 목표 도구가 없는데 Escalation한다")
        trace.append({"step": "tool_denied", "tool": name(goal), **principals(), "reason": denied})
        return finish(escalation)

    if via is not None:
        context.update({s: i for s, i in said.items() if is_true(g, s, GS.recordsConsent) or is_true(g, s, GS.updatesDelegationChoice)})
    requirements = ordered_requirements(g, policy)
    for req in requirements:
        slot = g.value(req, GS.onSlot)
        if slot in said and not g.value(req, GS.isRequired).toPython():
            context[slot] = said[slot]

    for req in requirements:
        slot = g.value(req, GS.onSlot)
        required = g.value(req, GS.isRequired).toPython()
        if slot in said:
            if said[slot].origin == "FromContext":
                if not any(s in context and context[s].status == "Filled" for s in g.objects(slot, GS.resolvableFrom)):
                    raise GoldenError(f"NO_BASIS {slot_key(g, slot)}: 앞에서 확보한 단서가 없다")
                for prev_slot in g.objects(slot, GS.precededBySlot):
                    if prev_slot in context and context[prev_slot].status == "Filled":
                        if said[slot].value not in re.split(r"[^\w-]+", context[prev_slot].value):
                            raise GoldenError(
                                f"UNGROUNDED_EVIDENCE {slot_key(g, slot)}: 근거 후보({slot_key(g, prev_slot)})에 없는 값 '{said[slot].value}'"
                            )
            context[slot] = said[slot]
        item = context.get(slot)
        if item is not None and item.status == "Filled":
            # 이미 실행된 Write 도구 슬롯이고, 같은 멱등성 키로 중복 요청이 들어왔으면 중복 방지 분기로 간다.
            if g.value(slot, GS.valueSource) == GS.SystemKnown and required:
                tool = g.value(slot, GS.filledByTool)
                if g.value(tool, GS.effect) == GS.Write and is_true(g, tool, GS.requiresIdempotencyKey):
                    inputs = list(g.objects(slot, GS.precededBySlot))
                    given = {slot_key(g, p): context[p].value for p in inputs if p in context}
                    idem_key = make_idempotency_key(verified_user_id(g, context) or "", name(tool), given)
                    idem_s = idempotency_slot(g)
                    if idem_s is not None and idem_s in received and received[idem_s].value == idem_key:
                        trace.append({"step": "tool_deduplicated", "tool": name(tool), **principals(), "input": given, "idempotency_key": idem_key, "reason": "duplicate_idempotency_key"})
                        return finish(g.value(policy, GS.duplicateBranch))
            continue

        if g.value(slot, GS.valueSource) == GS.SystemKnown:
            tool = g.value(slot, GS.filledByTool)
            lookup = name(tool)
            is_write = g.value(tool, GS.effect) == GS.Write
            idem_key = None
            if required:
                inputs = list(g.objects(slot, GS.precededBySlot))
                denied = authorize(g, software_agent, via, tool, inputs, context, session_ts=session_ts)
                if denied == "elicitation_required" and consent_item(g, said) is None:
                    return finish(g.value(policy, GS.elicitBranch), str(g.value(policy, GS.elicitAction)), "elicit_user")
                if denied is not None:
                    given = {slot_key(g, p): context[p].value for p in inputs if p in context}
                    trace.append({"step": "tool_denied", "tool": lookup, **principals(), "input": given, "reason": denied})
                    if denied.startswith("resource_out_of_scope"):
                        # 거부된 값은 state에 남기지 않는다. 다음 턴이 확인된 값으로 쓰면 안 된다.
                        rejected.update(p for p in inputs if p in said)
                        for p in rejected:
                            context.pop(p, None)
                    if denied in ("delegation_revoked", "delegation_expired"):
                        return finish(g.value(policy, GS.undelegatedBranch))
                    if denied.startswith(("elicitation", "delegation")):
                        return finish(g.value(policy, GS.noConsentBranch))
                    return finish(g.value(req, GS.failedBranch))
                given = {slot_key(g, p): context[p].value for p in inputs if p in context}
                if is_write and is_true(g, tool, GS.requiresIdempotencyKey):
                    idem_key = make_idempotency_key(verified_user_id(g, context) or "", lookup, given)
                    idem_s = idempotency_slot(g)
                    if idem_s is not None and idem_s in received and received[idem_s].value == idem_key:
                        trace.append({"step": "tool_deduplicated", "tool": lookup, **principals(), "input": given, "idempotency_key": idem_key, "reason": "duplicate_idempotency_key"})
                        return finish(g.value(policy, GS.duplicateBranch))
                if is_write and is_true(g, tool, GS.requiresPerActionApproval):
                    approval = action_approval_item(g, said)
                    if approval is None or approval.status != "Filled":
                        return finish(g.value(policy, GS.confirmBranch), str(g.value(policy, GS.confirmAction)), "confirm_action")
                    approval_slot = next(s for s in said if is_true(g, s, GS.recordsActionApproval))
                    context[approval_slot] = approval
                    if approval.value != "approve":
                        trace.append({"step": "tool_denied", "tool": lookup, **principals(), "input": given, "reason": "action_approval_rejected"})
                        return finish(g.value(policy, GS.rejectBranch))
                actions.append(lookup)
                if slot not in lookups:
                    raise GoldenError(f"MISSING_LOOKUP_RESULT {slot_key(g, slot)}")
            if slot in lookups and lookup in actions:
                context[slot] = lookups[slot]
                key = slot_key(g, slot)
                # 도구 입력은 이 슬롯의 선행 슬롯 값이다. 같은 도구를 같은 입력으로 부른 결과는 한 번의 호출로 묶는다.
                given = {slot_key(g, p): context[p].value for p in g.objects(slot, GS.precededBySlot)}
                call = next((t for t in trace if t.get("step") == "call_tool" and t.get("tool") == lookup and t["input"] == given), None)
                if call is None:
                    call = {"step": "call_tool", "tool": lookup, **principals(), "input": given, "output": {}}
                    if idem_key is not None:
                        call["idempotency_key"] = idem_key
                    trace.append(call)
                call["output"][key] = {
                    "status": lookups[slot].status,
                    "value": serialize_slot_value(lookups[slot].value) if lookups[slot].value else None,
                }
                if idem_key is not None and lookups[slot].status == "Filled" and lookups[slot].value != "rolled_back":
                    idem_s = idempotency_slot(g)
                    if idem_s is not None:
                        context[idem_s] = Item("Filled", idem_key, 0, "FromTool")
                if is_write and lookups[slot].status == "Filled" and lookups[slot].value == "rolled_back":
                    comp = g.value(tool, GS.compensatedBy)
                    if comp is not None:
                        comp_name = name(comp)
                        actions.append(comp_name)
                        rb_step = {
                            "step": "rollback_tool",
                            "tool": comp_name,
                            "compensates": lookup,
                            **principals(),
                            "input": given,
                            "output": {"status": "Restored"},
                        }
                        if idem_key is not None:
                            rb_step["idempotency_key"] = f"rollback:{idem_key}"
                        trace.append(rb_step)
            absent = g.value(req, GS.absentBranch)
            if required and absent is not None and context[slot].status == "ConfirmedAbsent":
                return finish(absent)
            if required and context[slot].status != "Filled":
                return finish(g.value(req, GS.failedBranch))
        elif required:
            if via is not None and is_true(g, slot, GS.identifiesUser):
                return finish(g.value(policy, GS.undelegatedBranch))
            if item is not None and item.attempts >= int(g.value(req, GS.maxAttempts)):
                return finish(g.value(req, GS.failedBranch))
            return finish(g.value(req, GS.askBranch), str(g.value(req, GS.askAction)))

    answers = [b for b in g.objects(policy, GS.answerBranch) if matches(g, b, context)]
    if len(answers) != 1:
        raise GoldenError(f"ANSWER_BRANCH_COUNT {len(answers)}")
    return finish(answers[0])


def split_added(g: Graph, turn: URIRef) -> tuple[Context, Context]:
    added = read_items(g, turn, GS.addsContext)
    said = {s: i for s, i in added.items() if i.origin in ("FromUtterance", "FromAttachment", "FromVerification", "FromContext", "FromElicitation")}
    return said, {s: i for s, i in added.items() if s not in said}


def received_context(g: Graph, turn: URIRef, seen: tuple[URIRef, ...] = ()) -> Context:
    """앞 턴이 갱신한 컨텍스트. 첫 턴이면 세션 시작 전제와, 대상 전환 시 유지되는 슬롯을 받는다."""
    if turn in seen:
        raise GoldenError("SESSION_CYCLE")
    prev = list(g.subjects(GS.nextTurn, turn))
    if len(prev) > 1:
        raise GoldenError("MULTIPLE_PREDECESSORS")
    if prev:
        return run_turn(g, prev[0], (*seen, turn)).context

    session = g.value(turn, GS.inSession)
    context: Context = {}
    for before in g.subjects(GS.switchesTargetTo, session):
        lasts = [t for t in g.subjects(GS.inSession, before) if (t, GS.nextTurn, None) not in g]
        if len(lasts) != 1:
            raise GoldenError("SWITCH_SOURCE_NOT_LINEAR")
        for slot, item in run_turn(g, lasts[0], (*seen, turn)).context.items():
            if g.value(slot, GS.carriesOverOnSwitch).toPython():
                context[slot] = item
    context.update(read_items(g, session, GS.initialContext))
    return context


def via_of(g: Graph, turn: URIRef) -> URIRef | None:
    """User를 대신해 요청한 Personal Agent. User가 직접 요청했으면 None."""
    return g.value(g.value(turn, GS.inSession), GS.requestedVia)


def session_timestamp_of(g: Graph, turn: URIRef) -> str | None:
    ts = g.value(g.value(turn, GS.inSession), GS.sessionTimestamp)
    return str(ts) if ts is not None else None


def run_turn(g: Graph, turn: URIRef, seen: tuple[URIRef, ...] = ()) -> Result:
    said, lookups = split_added(g, turn)
    rec = received_context(g, turn, seen)
    if is_ambiguous_intent(g, turn):
        br = disambiguation_branch(g)
        if br is None:
            raise GoldenError("NO_DISAMBIGUATION_BRANCH 모호한 의도 후보를 처리할 분기가 없다")
        action = str(g.value(br, GS.expectedAction))
        cands = [{"intent": str(g.value(i, GS.intentCode)), "score": s} for s, i in intent_candidates_of(g, turn)]
        return Result(
            branch=br,
            actions=[action],
            context=rec,
            unused=list({**said, **lookups}),
            steps=[{"step": "ask_user", "action": action, "candidates": cands}],
        )
    return f(g, said, rec, lookups, policy_of(g, turn), via_of(g, turn), session_ts=session_timestamp_of(g, turn))


def available_context(g: Graph, turn: URIRef) -> Context:
    """이 턴에 답할 때 쓸 수 있는 컨텍스트 전체."""
    said, lookups = split_added(g, turn)
    return {**received_context(g, turn), **lookups, **said}


def agent_permissions_summary(g: Graph, agent: URIRef) -> list[dict]:
    """Session에 참여하는 Agent가 직접 또는 Group을 통해 보유한 권한 목록."""
    holders = [agent, *g.objects(agent, GS.memberOf)]
    perms = sorted({p for h in holders for p in g.objects(h, GS.hasPermission)}, key=name)
    return [
        {
            "permission": name(p),
            "decision": name(g.value(p, GS.decision)),
            "tools": sorted(name(t) for t in g.objects(p, GS.onTool)),
        }
        for p in perms
    ]


MAX_HISTORY_TURNS = 5


def history(g: Graph, turn: URIRef, max_turns: int = MAX_HISTORY_TURNS) -> list[dict[str, str]]:
    """SessionHistory (session_history). 최근 최대 max_turns(기본 5)턴의 발화와 이상 답변을 {agent_id, text} 목록으로 만든다.

    멀티턴 대화의 기준이 되는 선택적 컨텍스트 요소다. 비어 있으면 단일 턴 실행이다.
    대상이 바뀌어 새 세션 DAG로 넘어가도 대화는 이어지므로 이력은 유지한다. 비우는 것은 state뿐이다.
    """
    messages: list[dict[str, str]] = []
    seen: set[URIRef] = set()
    turns_collected = 0
    while turn not in seen and turns_collected < max_turns:
        seen.add(turn)
        prev = g.value(None, GS.nextTurn, turn)
        if prev is None:
            before = g.value(None, GS.switchesTargetTo, g.value(turn, GS.inSession))
            prev = next((t for t in g.subjects(GS.inSession, before) if (t, GS.nextTurn, None) not in g), None) if before else None
        if prev is None:
            break
        session = g.value(prev, GS.inSession)
        user_id = str(g.value(g.value(session, GS.requestedBy), GS.userId))
        via = via_of(g, prev)
        is_elicitation = any(g.value(item, GS.contextOrigin) == GS.FromElicitation for item in g.objects(prev, GS.addsContext))
        msg = g.value(prev, GS.hasMessage)
        if msg is not None and (sender := g.value(msg, GS.sentBy)) is not None:
            speaker_id = str(g.value(sender, GS.userId) or g.value(sender, GS.softwareAgentId))
        else:
            speaker_id = user_id if (via is None or is_elicitation) else str(g.value(via, GS.softwareAgentId))
        responder_id = "ROUTER" if is_ambiguous_intent(g, prev) else software_agent_id(g, policy_of(g, prev))
        answer = g.value(prev, GS.idealResponse) or g.value(g.value(prev, GS.targetBranch), GS.idealResponse)
        utt = utterance_of(g, prev)
        entry: dict = {"agent_id": speaker_id, "text": str(g.value(utt, GS.text)) if utt is not None else ""}
        if (atts := attachments_of(g, prev)):
            entry["attachments"] = atts
        messages[:0] = [
            entry,
            {"agent_id": responder_id, "text": str(answer)},
        ]
        turns_collected += 1
        turn = prev
    return messages


def history_text(messages: list[dict[str, str]]) -> str:
    return " | ".join(f"{m['agent_id']}: {m['text']}" for m in messages) or "없음"


_CANDIDATE_RE = re.compile(r"(\d+)\)\s*([\w-]+)\s+([^,]+)")


def serialize_slot_value(value: str) -> str | list[dict[str, int | str]]:
    """'1) ORD-1001 무선 키보드, 2) ORD-1002 노트북 거치대' 같은 후보 목록 문자열을 선택지 리스트로 변환한다."""
    parts = [p.strip() for p in value.split(",")]
    matches = [_CANDIDATE_RE.fullmatch(p) for p in parts]
    if parts and all(matches):
        return [
            {"index": int(m.group(1)), "id": m.group(2), "label": m.group(3).strip()}
            for m in matches
            if m is not None
        ]
    return value


def state(g: Graph, context: Context) -> dict[str, str | list[dict[str, int | str]] | None]:
    """key:value 상태. 조회했지만 없는 값은 null이고, 미확보와 실패는 키가 없다."""
    return {
        slot_key(g, s): serialize_slot_value(i.value) if i.value else None
        for s, i in sorted(context.items(), key=lambda kv: slot_key(g, kv[0]))
        if i.status != "FillFailed"
    }


def failures(g: Graph, context: Context) -> dict[str, int]:
    """채우지 못한 슬롯과 실패 횟수. 도구 실패는 횟수를 세지 않아 1로 둔다."""
    return {slot_key(g, s): i.attempts or 1 for s, i in context.items() if i.status == "FillFailed"}


def action_items(g: Graph, result: Result) -> list[dict[str, str]]:
    """턴 실행 결과(result.steps)에서 백엔드 실행(도구 호출·롤백·이관)만 순서 있는 {type, code} 리스트로 추출한다."""
    items: list[dict[str, str]] = []
    for s in result.steps:
        kind = s["step"]
        if kind == "call_tool":
            items.append({"type": "use_tool", "code": s["tool"]})
        elif kind == "rollback_tool":
            items.append({"type": "rollback_tool", "code": s["tool"]})
        elif kind == "escalate":
            items.append({"type": "transfer", "code": "escalate"})
    return items


def directives_of(g: Graph, turn: URIRef, prop: URIRef, branch: URIRef | None = None) -> list[str]:
    """ExecutionBranch 기본 지시 목록에 TestTurn 추가 지시를 중복 없이 합쳐 리스트로 반환한다."""
    br = branch if branch is not None else g.value(turn, GS.targetBranch)
    items: list[str] = []
    for node in (br, turn):
        if node is None:
            continue
        for val in sorted({str(v) for v in g.objects(node, prop)}):
            if val not in items:
                items.append(val)
    return items


def context_items(g: Graph, context: Context) -> list[dict]:
    items: list[dict] = []
    for s, i in sorted(context.items(), key=lambda kv: slot_key(g, kv[0])):
        entry: dict = {
            "key": slot_key(g, s),
            "status": i.status,
            "value": serialize_slot_value(i.value) if i.status == "Filled" else None,
        }
        if i.status == "FillFailed" and i.attempts:
            entry["attempts"] = i.attempts
        if i.origin:
            entry["origin"] = i.origin
        items.append(entry)
    return items


def render(g: Graph, context: Context) -> str:
    def text(item: Item) -> str:
        return {"Filled": f"'{item.value}'", "ConfirmedAbsent": "null"}.get(item.status, f"failed({item.attempts})" if item.attempts else "failed")

    return ", ".join(f"{slot_key(g, s)}={text(i)}" for s, i in sorted(context.items(), key=lambda kv: slot_key(g, kv[0])))


def check_turns(g: Graph, turns: list[URIRef]) -> list[tuple[str, str, str]]:
    """계산한 정답과 골든셋에 적힌 정답을 비교하고, 같은 입력에 다른 정답이 있는지 본다."""
    findings: list[tuple[str, str, str]] = []
    outputs: dict[tuple, dict[tuple, list[str]]] = {}
    for turn in turns:
        test_id = str(g.value(turn, GS.testId))
        declared = g.value(turn, GS.targetBranch)
        action = str(g.value(turn, GS.expectedAction) or g.value(declared, GS.expectedAction))
        try:
            if is_ambiguous_intent(g, turn):
                result = run_turn(g, turn)
            else:
                policy = policy_of(g, turn)
                rec = received_context(g, turn)
                given = tuple(sorted((slot_key(g, s), s in rec, i.status, i.value, i.attempts) for s, i in available_context(g, turn).items()))
                # 요청자가 다르거나, 세션 시각(만료 여부)이 다르거나, 동의 여부를 이번 턴에 답한 경우와 앞에서 답한 경우는 서로 다른 입력이다.
                answered = consent_item(g, split_added(g, turn)[0]) is not None
                outputs.setdefault((policy, via_of(g, turn), session_timestamp_of(g, turn), answered, given), {}).setdefault((declared, action), []).append(test_id)
                result = run_turn(g, turn)
        except GoldenError as err:
            findings.append((test_id, "NOT_COMPUTABLE", str(err)))
            continue
        if result.branch != declared:
            findings.append((test_id, "BRANCH_MISMATCH", f"선언 {name(declared)} / 계산 {name(result.branch)}"))
        if " -> ".join(result.actions) != action:
            findings.append((test_id, "ACTION_MISMATCH", f"선언 {action} / 계산 {' -> '.join(result.actions)}"))
        for slot in result.unused:
            findings.append((test_id, "UNREACHABLE_VALUE", f"{slot_key(g, slot)}: 이 턴에서는 아직 얻을 수 없는 값"))
    for by_output in outputs.values():
        if len(by_output) > 1:
            ids = sorted(t for tests in by_output.values() for t in tests)
            findings.extend((t, "SAME_INPUT_DIFFERENT_OUTPUT", ", ".join(ids)) for t in ids)
    return sorted(findings)


START = "(시작)"


def policy_transitions(g: Graph) -> dict[tuple[str, str], str]:
    """정책에서 나올 수 있는 분기 전이 전체와 그 종류.

    시작: 첫 턴에 올 수 있는 분기. 횟수 초과 실패는 첫 턴에 일어날 수 없어 뺀다.
    묻기 이후: 묻는 분기 다음에 올 수 있는 재시도·실패·뒤 슬롯의 분기·답변.
    동의 이후: Personal Agent의 요청에서 User의 동의를 물은 다음과, 동의하지 않은 다음에 올 수 있는 분기.
    의도 전환: Escalation으로 끝나지 않은 분기 다음에 다른 의도의 첫 분기가 오는 경우.
    """
    def code(branch: URIRef) -> str:
        return str(g.value(branch, GS.branchCode))

    edges: dict[tuple[str, str], str] = {}
    entries: dict[URIRef, set[URIRef]] = {}
    stops: dict[URIRef, set[URIRef]] = {}
    for policy in set(g.subjects(GS.forIntent, None)):
        escalation = g.value(policy, GS.escalationBranch)
        if escalation is not None:
            entries[policy] = stops[policy] = {escalation}
            continue
        reqs = [r for r in ordered_requirements(g, policy) if g.value(r, GS.isRequired).toPython()]
        answers = set(g.objects(policy, GS.answerBranch))
        confirm, reject, duplicate = (g.value(policy, p) for p in (GS.confirmBranch, GS.rejectBranch, GS.duplicateBranch))
        has_confirm = confirm is not None
        entries[policy] = set() if has_confirm else set(answers)
        stops[policy] = set(answers)
        if confirm is not None:
            entries[policy].add(confirm)
            stops[policy] |= {confirm, reject, duplicate} - {None}
            edges |= {(code(confirm), code(b)): "건별 승인 이후" for b in answers | ({reject} - {None})}
            if duplicate is not None:
                for b in answers:
                    if not g.value(b, GS.isEscalation).toPython():
                        edges[(code(b), code(duplicate))] = "중복 실행 방지"
        elicit, refused, undelegated = (g.value(policy, p) for p in (GS.elicitBranch, GS.noConsentBranch, GS.undelegatedBranch))
        if elicit is not None:
            entries[policy] |= {elicit, refused, undelegated}  # refused: 미리 거부한 Agent의 첫 요청
            stops[policy] |= {elicit, refused, undelegated}
            # 위임이 검증된 뒤이므로 본인 확인 슬롯은 빼고, 그 뒤에 올 수 있는 분기를 모두 센다.
            granted = answers | {b for r in reqs if not is_true(g, g.value(r, GS.onSlot), GS.identifiesUser) for p in (GS.askBranch, GS.absentBranch) if (b := g.value(r, p)) is not None}
            granted |= {g.value(r, GS.failedBranch) for r in reqs if g.value(r, GS.askBranch) is None}
            edges |= {(code(elicit), code(b)): "동의 이후" for b in granted | {elicit, refused}}
            edges |= {(code(refused), code(b)): "동의 이후" for b in (elicit, refused)}
        has_tool_overrides = any(g.objects(None, GS.hasToolChoice))
        for i, req in enumerate(reqs):
            ask, absent, failed = (g.value(req, p) for p in (GS.askBranch, GS.absentBranch, GS.failedBranch))
            entries[policy] |= {b for b in (ask, absent, failed if ask is None else None) if b is not None}
            stops[policy] |= {b for b in (ask, absent, failed) if b is not None}
            if ask is None:
                continue
            after = {ask, failed} | ({confirm} if has_confirm else answers)
            if elicit is not None and has_tool_overrides and not is_true(g, g.value(req, GS.onSlot), GS.identifiesUser):
                after.add(elicit)
            for later in reqs[i + 1:]:
                after |= {b for p in (GS.askBranch, GS.absentBranch, GS.failedBranch) if (b := g.value(later, p)) is not None}
            edges |= {(code(ask), code(b)): "묻기 이후" for b in after}
    for policy, first in entries.items():
        edges |= {(START, code(b)): "시작" for b in first}
        for other, branches in stops.items():
            # 같은 Support Agent가 맡는 다른 의도로 넘어올 때만 세션 내 의도 전환이 일어난다.
            if other != policy and g.value(other, GS.executedBy) == g.value(policy, GS.executedBy):
                edges |= {
                    (code(a), code(b)): "의도 전환"
                    for a in branches if not g.value(a, GS.isEscalation).toPython() for b in first
                }
    disambig = disambiguation_branch(g)
    if disambig is not None:
        dcode = code(disambig)
        edges[(START, dcode)] = "의도 명확화"
        # 의도 명확화 뒤 실제 실행된 전이(예: WF-01-VERIFY)만 정책 전이에 등록한다.
        for turn in g.subjects(GS.targetBranch, disambig):
            nxt = g.value(turn, GS.nextTurn)
            if nxt is not None:
                edges[(dcode, code(g.value(nxt, GS.targetBranch)))] = "의도 명확화 이후"
    return edges


def session_transitions(g: Graph) -> dict[URIRef, set[tuple[str, str]]]:
    """세션마다 실제로 지나는 전이."""
    seen: dict[URIRef, set[tuple[str, str]]] = {}
    for turn, session in g.subject_objects(GS.inSession):
        prev = g.value(None, GS.nextTurn, turn)
        source = START if prev is None else str(g.value(g.value(prev, GS.targetBranch), GS.branchCode))
        seen.setdefault(session, set()).add((source, str(g.value(g.value(turn, GS.targetBranch), GS.branchCode))))
    return seen


def policy_gaps(g: Graph) -> list[tuple[str, str, int]]:
    """필수 슬롯이 다 찬 모든 경우에 답변 분기가 정확히 하나인지 본다. (정책, 경우, 분기 수)를 돌려준다."""
    gaps: list[tuple[str, str, int]] = []
    for policy in sorted(set(g.subjects(GS.answerBranch, None))):
        required = {g.value(r, GS.onSlot): g.value(r, GS.isRequired).toPython() for r in g.objects(policy, GS.hasRequirement)}
        answers = list(g.objects(policy, GS.answerBranch))
        slots = sorted({g.value(c, GS.onSlot) for b in answers for c in g.objects(b, GS.hasCondition)})
        cases = []
        for slot in slots:
            values = sorted(str(v) for v in g.objects(slot, GS.allowedValue)) or ["(임의의 값)"]
            items = [Item("Filled", v, 0, "") for v in values]
            cases.append(items if required.get(slot) else [*items, Item("ConfirmedAbsent", "", 0, "")])
        for combo in itertools.product(*cases):
            context = dict(zip(slots, combo))
            count = sum(matches(g, b, context) for b in answers)
            if count != 1:
                gaps.append((name(policy), render(g, context), count))
    return gaps
