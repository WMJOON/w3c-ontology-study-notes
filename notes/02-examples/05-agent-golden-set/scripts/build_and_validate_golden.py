#!/usr/bin/env python3
"""
시나리오 · 세션 기반 Agent System 골든셋 온톨로지 검증 및 표준 10개 열 JSON/CSV 변환 스크립트.

기능:
  1) 정상 그래프(TBox + workflows.ttl) SHACL 및 SPARQL 품질 게이트 점검
     + 정책·슬롯에서 계산한 정답(turn_function.f)과 골든셋에 적힌 정답 비교
  2) 위반 그래프(violations.ttl) 음성 테스트 — 41종 위반(V1~V41) 탐지 검증
  3) queries/01-골든셋_추출.rq 실행 -> 표준 10개 열 JSON/CSV 추출
  4) 운영 Confidence 분포 변화(W48->W49) 및 CandidateIntent 감지
  5) 턴별 갱신된 컨텍스트 · 대상 변경 새 DAG 전환 · 대화 유형 그래프 · 최소 세션 커버리지 분석

실행:
  python3 notes/02-examples/05-agent-golden-set/scripts/build_and_validate_golden.py
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace

from turn_function import (
    GS, action_items, agent_permissions_summary, attachments_of, is_ambiguous_intent, software_agent_id, available_context, check_turns, context_items, directives_of, failures, history, history_text, intent_of, name, policy_gaps, policy_of, policy_transitions, received_context, render,
    run_turn, split_added,
    delegation_choice, session_transitions, state, utterance_of, via_of,
)

BASE = Path(__file__).resolve().parent.parent
SH = Namespace("http://www.w3.org/ns/shacl#")


def load_graph(*paths: Path) -> Graph:
    g = Graph()
    for p in paths:
        g.parse(p, format="turtle")
    return g


def run_shacl(data_graph: Graph, shapes_graph: Graph) -> tuple[bool, list[tuple[str, str]]]:
    conforms, results_graph, _ = validate(
        data_graph,
        shacl_graph=shapes_graph,
        inference="rdfs",
        abort_on_first=False,
        advanced=True,
    )
    findings: list[tuple[str, str]] = []
    for res in results_graph.subjects(None, SH.ValidationResult):
        focus = str(results_graph.value(res, SH.focusNode) or "").split("/")[-1]
        msg = str(results_graph.value(res, SH.resultMessage) or "")
        findings.append((focus, msg))
    findings.sort()
    return bool(conforms), findings


def turns_of(g: Graph) -> list:
    return sorted(g.subjects(GS.testId, None), key=lambda t: str(g.value(t, GS.testId)))


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate golden-set ontology and export standard 10-column JSON/CSV.")
    parser.add_argument("--out-dir", type=Path, default=None, help="JSON/CSV 저장 폴더")
    args = parser.parse_args()

    tbox = BASE / "ontology/agent-golden-tbox.ttl"
    rbox = BASE / "ontology/agent-golden-rbox.ttl"
    workflows = BASE / "data/workflows.ttl"
    violations = BASE / "data/violations.ttl"
    shapes = load_graph(BASE / "shapes/golden-shapes.ttl")

    q_extract = (BASE / "queries/01-골든셋_추출.rq").read_text(encoding="utf-8")
    q_dup = (BASE / "queries/02-중복_발화_탐지.rq").read_text(encoding="utf-8")
    q_order = (BASE / "queries/03-조회순서_선행의존_점검.rq").read_text(encoding="utf-8")
    q_cov = (BASE / "queries/04-존_상승_및_커버리지_집계.rq").read_text(encoding="utf-8")
    q_drift = (BASE / "queries/05-신뢰도_분포변화_감지.rq").read_text(encoding="utf-8")
    q_cand = (BASE / "queries/06-후보의도_승격대기_조회.rq").read_text(encoding="utf-8")
    q_mod = (BASE / "queries/07-테스트_전이체인과_커버리지.rq").read_text(encoding="utf-8")
    q_ctx = (BASE / "queries/08-세션_컨텍스트_흐름_점검.rq").read_text(encoding="utf-8")

    q_same = (BASE / "queries/10-같은_발화_다른_정답.rq").read_text(encoding="utf-8")

    print("=" * 76)
    print("1. 정상 골든셋 온톨로지 검증 (TBox + RBox + workflows.ttl)")
    print("=" * 76)
    g_clean = load_graph(tbox, rbox, workflows)
    conforms, findings = run_shacl(g_clean, shapes)
    dup_clean = list(g_clean.query(q_dup))
    order_clean = list(g_clean.query(q_order))
    ctx_clean = list(g_clean.query(q_ctx))
    print(f"SHACL 검증 결과      : {'PASS' if conforms else 'FAIL'} (위반 {len(findings)}건)")
    print(f"SPARQL 중복 발화     : {len(dup_clean)}건")
    print(f"SPARQL 선행조회 누락 : {len(order_clean)}건")
    print(f"SPARQL 세션 컨텍스트 : {len(ctx_clean)}건")
    fn_clean = check_turns(g_clean, turns_of(g_clean))
    print(f"정답 계산값 불일치   : {len(fn_clean)}건 (턴 {len(turns_of(g_clean))}개)")
    gaps_clean = policy_gaps(g_clean)
    print(f"답변 분기 공백·중복  : {len(gaps_clean)}건")
    if not conforms or dup_clean or order_clean or ctx_clean or fn_clean or gaps_clean:
        for f, m in findings:
            print(f"  - [{f}] {m}")
        for row in [*ctx_clean, *fn_clean, *gaps_clean]:
            print("  - " + " | ".join(str(x) for x in row))
        return 1

    print("\n" + "=" * 76)
    print("2. 음성 테스트 (violations.ttl 41종 위반 탐지 검증)")
    print("=" * 76)
    g_bad = load_graph(tbox, rbox, workflows, violations)
    bad_conforms, bad_findings = run_shacl(g_bad, shapes)
    dup_bad = list(g_bad.query(q_dup))
    ctx_bad = list(g_bad.query(q_ctx))
    print(f"SHACL 탐지 건수 : {len(bad_findings)}건")
    for focus, msg in bad_findings:
        print(f"  - [SHACL] {focus}: {msg}")
    print(f"SPARQL 중복 탐지: {len(dup_bad)}건")
    for u1, u2, txt in dup_bad:
        print(f"  - [SPARQL-DUP] {str(u1).split('/')[-1]} == {str(u2).split('/')[-1]} : \"{txt}\"")
    print(f"SPARQL 컨텍스트 : {len(ctx_bad)}건")
    for tid, kind, detail in ctx_bad:
        print(f"  - [SPARQL-CTX] {tid} ({kind}): {detail}")

    fn_bad = check_turns(g_bad, turns_of(g_bad))
    fn_bad = [row for row in fn_bad if row[0].startswith("BAD-")]
    print(f"정답 계산 비교  : {len(fn_bad)}건")
    for tid, kind, detail in fn_bad:
        print(f"  - [FUNCTION] {tid} ({kind}): {detail}")

    gaps_bad = policy_gaps(g_bad)
    print(f"답변 분기 점검  : {len(gaps_bad)}건")
    for pol, case, count in gaps_bad:
        print(f"  - [POLICY] {pol}: {case} -> 답변 분기 {count}개")

    shacl_hits = {f"{f}|{m}" for f, m in bad_findings}

    def shacl_hit(focus: str, words: str) -> bool:
        return any(h.startswith(focus + "|") and words in h for h in shacl_hits)

    fn_hits = {(tid, kind) for tid, kind, _ in fn_bad}
    caught = {
        "V1": shacl_hit("UTT-BAD-LANG", "xsd:string"),
        "V2": any({name(a), name(b)} == {"UTT-04", "UTT-BAD-DUP"} for a, b, _ in dup_bad),
        "V3": shacl_hit("TURN-BAD-PREVERIFY", "User를 확인") and ("BAD-01/T1", "UNREACHABLE_VALUE") in fn_hits,
        "V4": shacl_hit("BR-BAD-RED", "Red"),
        "V5": shacl_hit("BR-BAD-MISSING", "mustNotInclude"),
        "V6": shacl_hit("CAND-BAD-NO-REVIEWER", "reviewedBy"),
        "V7": shacl_hit("TURN-BAD-AFTER-ESCALATION", "후속 Agent 턴"),
        "V8": shacl_hit("TURN-BAD-TARGET-LEAK", "대상 개체") and any(str(r[0]) == "BAD-03/T2" for r in ctx_bad),
        "V9": shacl_hit("ITEM-BAD-ORIGIN", "발화·첨부에서"),
        "V10": ("BAD-05/T1", "BRANCH_MISMATCH") in fn_hits
        and any(r[:2] == ("BAD-05/T1", "SAME_INPUT_DIFFERENT_OUTPUT") and "SES-04/T1" in r[2] for r in fn_bad),
        "V11": shacl_hit("REQ-BAD-ASK-SYSTEM", "askBranch"),
        "V12": shacl_hit("ITEM-BAD-VALUE", "allowedValue"),
        "V13": any(count == 2 for _, _, count in gaps_bad),
        "V14": any(r[:2] == ("BAD-07/T1", "NOT_COMPUTABLE") and "NO_BASIS" in r[2] for r in fn_bad),
        "V15": shacl_hit("UTT-BAD-ANSWER", "발화(Utterance)에 둘 수 없습니다"),
        "V17": shacl_hit("BR-BAD-UNAUTHORIZED", "허용되지 않은 도구"),
        "V18": {("BAD-09/T1", "BRANCH_MISMATCH"), ("BAD-09/T1", "UNREACHABLE_VALUE")} <= fn_hits,
        "V19": shacl_hit("TURN-BAD-USER", "세션의 User"),
        "V20": shacl_hit("USER-002", "중 하나여야"),
        "V21": shacl_hit("ITEM-BAD-CONSENT", "직접 답한 값"),
        "V22": shacl_hit("SES-BAD-DELEGATE", "위임한 User"),
        "V23": {("BAD-12/T1", "BRANCH_MISMATCH"), ("BAD-12/T1", "UNREACHABLE_VALUE")} <= fn_hits,
        "V25": ("BAD-13/T1", "BRANCH_MISMATCH") in fn_hits,
        "V26": shacl_hit("DELEG-BAD-NO-CHOICE", "User의 선택"),
        "V27": shacl_hit("DELEG-BAD-DUP-TOOL", "도구별 선택"),
        "V28": shacl_hit("ITEM-BAD-CHOICE-ORIGIN", "직접 답한 값"),
        "V29": {("BAD-15/T1", "BRANCH_MISMATCH"), ("BAD-15/T1", "UNREACHABLE_VALUE")} <= fn_hits,
        "V30": {("BAD-16/T1", "BRANCH_MISMATCH"), ("BAD-16/T1", "UNREACHABLE_VALUE")} <= fn_hits,
        "V31": shacl_hit("TOOL-BAD-WRITE-UNSAFE", "건별 승인"),
        "V32": {("BAD-17/T1", "BRANCH_MISMATCH"), ("BAD-17/T1", "UNREACHABLE_VALUE")} <= fn_hits,
        "V33": shacl_hit("ITEM-BAD-APPROVAL-ORIGIN", "직접 답한 값"),
        "V34": {("BAD-19/T1", "BRANCH_MISMATCH"), ("BAD-19/T1", "ACTION_MISMATCH")} <= fn_hits,
        "V35": shacl_hit("ITEM-BAD-VERIFY-UTTERANCE", "allowedOrigin"),
        "V36": shacl_hit("ITEM-BAD-WRONG-TOOL", "evidenceTool"),
        "V37": any(r[:2] == ("BAD-22/T1", "NOT_COMPUTABLE") and "UNGROUNDED_EVIDENCE" in r[2] for r in fn_bad),
        "V38": {("BAD-23/T1", "BRANCH_MISMATCH"), ("BAD-23/T1", "UNREACHABLE_VALUE")} <= fn_hits,
        "V39": shacl_hit("ITEM-BAD-ATTACH-SYSTEM", "allowedOrigin"),
        "V40": shacl_hit("ITEM-BAD-ATTACH-VERIFY", "allowedOrigin"),
        "V41": {("BAD-26/T1", "BRANCH_MISMATCH"), ("BAD-26/T1", "ACTION_MISMATCH")} <= fn_hits,
        "V24": shacl_hit("LookupOrder", "Agent나 Group에만"),
        "V16": shacl_hit("TURN-BAD-NO-INTENT", "이어받을 앞 턴") and any(r[0] == "BAD-08/T1" and "NO_INTENT" in r[2] for r in fn_bad),
    }
    missed = [code for code, ok in caught.items() if not ok]
    if bad_conforms or missed:
        print(f"[FAIL] 기대한 규칙으로 탐지하지 못한 위반: {missed}")
        return 1
    print(f"-> [PASS] 위반 {len(caught)}종(V1~V{len(caught)}) 모두 기대한 규칙으로 탐지됨!")

    print("\n" + "=" * 76)
    print("3. SPARQL 기반 표준 10개 열 골든셋 추출 (JSON / CSV)")
    print("=" * 76)
    rows: list[dict] = []
    turn_by_id = {str(g_clean.value(t, GS.testId)): t for t in turns_of(g_clean)}
    print(f"{'test_id':<10s} | {'존(난이도)':<13s} | {'expected_action':<26s} | {'user_message'}")
    print("-" * 76)
    for r in g_clean.query(q_extract):
        turn = turn_by_id[str(r.testId)]
        cat = "의도 명확화 (Ambiguous)" if is_ambiguous_intent(g_clean, turn) else str(g_clean.value(intent_of(g_clean, turn), GS.category))
        rec = received_context(g_clean, turn)
        said, _ = split_added(g_clean, turn)
        res = run_turn(g_clean, turn)
        item = {
            "id": str(r.testId),
            "category": cat,
            "difficulty": str(r.difficulty),
            "input": {
                "text": str(r.userMessage),
                "attached": attachments_of(g_clean, turn),
            },
            "session_history": history(g_clean, turn),
            "context": context_items(g_clean, rec),
            "expected_activity": {
                "extracted_context": context_items(g_clean, said),
                "action": action_items(g_clean, res),
                "updated_context": context_items(g_clean, res.context),
                "answer": str(r.idealResponse),
            },
            "guide": {
                "must_include": directives_of(g_clean, turn, GS.mustInclude),
                "must_not_include": directives_of(g_clean, turn, GS.mustNotInclude),
            },
        }
        rows.append(item)
        zn = f"{r.zoneName}({r.difficulty})"
        print(f"{item['id']:<10s} | {zn:<13s} | {str(r.expectedAction):<26s} | {item['input']['text']}")

    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        json_path = args.out_dir / "골든셋-세션.json"
        csv_path = args.out_dir / "골든셋-세션.csv"
        json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        csv_rows = [
            {
                "id": row["id"],
                "category": row["category"],
                "difficulty": row["difficulty"],
                "session_history": history_text(row["session_history"]),
                "text": row["input"]["text"],
                "attached": ", ".join(a["name"] for a in row["input"]["attached"]),
                "context": render(g_clean, received_context(g_clean, turn_by_id[row["id"]])),
                "extracted_context": render(g_clean, split_added(g_clean, turn_by_id[row["id"]])[0]),
                "action": " -> ".join(f"{a['type']}:{a['code']}" for a in row["expected_activity"]["action"]),
                "updated_context": render(g_clean, run_turn(g_clean, turn_by_id[row["id"]]).context),
                "answer": row["expected_activity"]["answer"],
                "must_include": " | ".join(row["guide"]["must_include"]),
                "must_not_include": " | ".join(row["guide"]["must_not_include"]),
            }
            for row in rows
        ]
        with csv_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
            writer.writeheader()
            writer.writerows(csv_rows)
        trace_path = args.out_dir / "골든셋-실행궤적.json"
        traces = [
            {
                "test_id": tid,
                # 세션의 실제 User. 채점용이며 SoftwareAgent에게 주지 않는다. SoftwareAgent는 본인 확인 뒤 state로만 안다.
                "requested_by": str(g_clean.value(g_clean.value(g_clean.value(turn, GS.inSession), GS.requestedBy), GS.userId)),
                "input": {
                    "user_message": str(g_clean.value(utt, GS.text)) if (utt := utterance_of(g_clean, turn)) is not None else "",
                    "attachments": attachments_of(g_clean, turn),
                    "context": {
                        "state": state(g_clean, received_context(g_clean, turn)),
                        "failures": failures(g_clean, received_context(g_clean, turn)),
                        "session_history": history(g_clean, turn),
                    },
                    "requested_via": str(g_clean.value(via, GS.softwareAgentId)) if (via := via_of(g_clean, turn)) else None,
                    "injecting_agent_permissions": agent_permissions_summary(
                        g_clean, via if via is not None else g_clean.value(g_clean.value(turn, GS.inSession), GS.requestedBy)
                    ),
                    "delegation_choice": delegation_choice(g_clean, via, g_clean.value(g_clean.value(turn, GS.inSession), GS.requestedBy)) if via else None,
                    "software_agent_id": "ROUTER" if is_ambiguous_intent(g_clean, turn) else software_agent_id(g_clean, policy_of(g_clean, turn)),
                    "policy": "ROUTING-DISAMBIG@1.0.0" if is_ambiguous_intent(g_clean, turn) else f"{g_clean.value(policy_of(g_clean, turn), GS.policyCode)}@{g_clean.value(policy_of(g_clean, turn), GS.policyVersion)}",
                },
                "expected": {
                    "steps": run_turn(g_clean, turn).steps,
                    "state": state(g_clean, run_turn(g_clean, turn).context),
                    "failures": failures(g_clean, run_turn(g_clean, turn).context),
                },
            }
            for tid, turn in turn_by_id.items()
        ]
        trace_path.write_text(json.dumps(traces, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"\n저장 완료: {json_path}, {csv_path}, {trace_path}")

    print("\n" + "=" * 76)
    print("4. 운영 Confidence 분포 변화(W48->W49) 및 CandidateIntent 감지")
    print("=" * 76)
    for r in g_clean.query(q_drift):
        pm, cm, dm = float(r.prevMean), float(r.currMean), float(r.deltaMean)
        pl, cl, dl = float(r.prevLowRatio) * 100, float(r.currLowRatio) * 100, float(r.deltaLowRatio) * 100
        print(f"  {str(r.workflowCode):<6s} | {r.prevWindow}->{r.currWindow} | conf {pm:.2f}->{cm:.2f} ({dm:+.2f}) | 저신뢰 {pl:4.1f}%->{cl:4.1f}% ({dl:+5.1f}%p) | {r.driftFlag}")
    print("[CandidateIntent]")
    for r in g_clean.query(q_cand):
        print(
            f"  {r.candidateCode} (근접:{r.nearestWorkflowCode}) | 표본 {r.sampleCount}건 | 평균conf {float(r.meanConfidence):.2f} | "
            f"상태:{r.reviewStatus} (검토:{r.reviewer}) | \"{r.utterance}\""
        )

    print("\n" + "=" * 76)
    print("5. 갱신된 컨텍스트 · 대상 전환 · 대화 유형 그래프 · 최소 세션 커버리지")
    print("=" * 76)
    print("[턴이 끝난 뒤의 컨텍스트]")
    for tid, turn in turn_by_id.items():
        print(f"  {tid}: {render(g_clean, run_turn(g_clean, turn).context) or '(비어 있음)'}")
    print("[세션별 커버 유형]")
    all_types = {
        str(r[0]) for r in g_clean.query("PREFIX gs: <https://example.org/ontology/golden-set#> SELECT ?c WHERE { ?x a gs:CoverageType ; gs:coverageCode ?c }")
    }
    ses_turns: dict[str, list[str]] = {}
    ses_covs: dict[str, set[str]] = {}
    for r in g_clean.query(q_mod):
        scode = f"{r.sessionCode}({r.caseType})"
        ses_turns.setdefault(scode, []).append(str(r.testId))
        covs = {x.strip() for x in str(r.coveredTypes).split(",") if x.strip()}
        ses_covs.setdefault(scode, set()).update(covs)

    for scode in sorted(ses_turns):
        print(f"  {scode:<12s}: {' -> '.join(ses_turns[scode]):<34s} | 커버({len(ses_covs[scode])}종): {', '.join(sorted(ses_covs[scode]))}")

    possible = policy_transitions(g_clean)
    ses_edges = {}
    for ses, edges in session_transitions(g_clean).items():
        ses_edges[f"{g_clean.value(ses, GS.sessionCode)}({g_clean.value(ses, GS.sessionCaseType)})"] = edges
    seen_edges = set().union(*ses_edges.values())
    print("[대화 유형 그래프]")
    for edge in sorted(set(possible) | seen_edges, key=lambda e: (possible.get(e, "?"), e)):
        mark = "검증" if edge in seen_edges else "미검증"
        print(f"  {mark} | {possible.get(edge, '정책에 없음')} | {edge[0]} -> {edge[1]}")
    unverified, undeclared = set(possible) - seen_edges, seen_edges - set(possible)
    print(f"전이 커버리지           : {len(set(possible) & seen_edges)}/{len(possible)}개 (정책에 없는 전이 {len(undeclared)}개)")

    print("[같은 발화, 다른 정답] 컨텍스트가 다르면 정답도 다르다")
    by_text: dict[str, list[str]] = {}
    for r in g_clean.query(q_same):
        by_text.setdefault(str(r.text), []).append(f"{r.branchCode}({r.example})")
    for text, outs in by_text.items():
        print(f'  "{text}" -> {len(outs)}가지: {", ".join(outs)}')

    # 최소 세션: 유형(노드)과 전이(엣지)를 모두 유지하는 가장 작은 조합.
    # 어떤 세션에만 있는 항목이 있으면 그 세션은 반드시 필요하므로 먼저 고정하고 나머지만 조합한다.
    targets = {s: covs | {f"{a} -> {b}" for a, b in ses_edges[s]} for s, covs in ses_covs.items()}
    all_targets = set().union(*targets.values())
    ses_keys = sorted(targets)
    forced = [s for s in ses_keys if targets[s] - set().union(*(targets[o] for o in ses_keys if o != s))]
    rest = [s for s in ses_keys if s not in forced]
    min_sessions = next(
        sorted((*forced, *comb))
        for k in range(len(rest) + 1)
        for comb in itertools.combinations(rest, k)
        if set().union(*(targets[s] for s in (*forced, *comb))) == all_targets
    )

    covered_all = set().union(*ses_covs.values()) & all_types
    redundant_ses = [s for s in ses_keys if s not in min_sessions]
    print(f"\n전체 유형 커버리지      : {len(covered_all)}/{len(all_types)}종 ({len(covered_all)/len(all_types)*100:.1f}%)")
    print(f"최소 실행 세션 집합     : {list(min_sessions)} (전체 {len(ses_keys)}개 중 {len(min_sessions)}개로 유형 {len(all_types)}종과 전이 {len(seen_edges)}개 유지)")
    print(f"중복 세션 후보          : {redundant_ses}")

    switches = list(
        g_clean.query(
            """
            PREFIX gs: <https://example.org/ontology/golden-set#>
            SELECT ?s1 ?e1 ?s2 ?e2 WHERE {
                ?a gs:sessionCode ?s1 ; gs:targetEntity ?ent1 ; gs:switchesTargetTo ?b .
                ?b gs:sessionCode ?s2 ; gs:targetEntity ?ent2 .
                BIND(STRAFTER(STR(?ent1), "golden-set/") AS ?e1)
                BIND(STRAFTER(STR(?ent2), "golden-set/") AS ?e2)
            }
            """
        )
    )
    for s1, e1, s2, e2 in switches:
        print(f"대상 변경 새 DAG 전환   : {s1}({e1}) =/=> {s2}({e2}) [대상에 묶인 슬롯만 초기화]")

    if covered_all != all_types or unverified or undeclared:
        print("[FAIL] 검증하지 않은 유형이나 전이, 또는 정책에 없는 전이가 있습니다.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
