#!/usr/bin/env python3
"""
시나리오 · 세션 기반 상담 골든셋 온톨로지 검증 및 표준 10개 열 JSON/CSV 변환 스크립트.

기능:
  1) 정상 그래프(TBox + scenarios.ttl) SHACL 및 SPARQL 품질 게이트 점검
  2) 위반 그래프(violations.ttl) 음성 테스트 — 8종 위반(V1~V8) 탐지 검증
  3) queries/01-골든셋_추출.rq 실행 -> 표준 10개 열 JSON/CSV 추출
  4) 운영 Confidence 분포 변화(W48->W49) 및 CandidateIntent 감지
  5) 단방향 세션 컨텍스트 전달 · 대상 변경 새 DAG 전환 · 최소 세션 커버리지 분석

실행:
  python3 notes/02-examples/05-scenario-golden-set/scripts/build_and_validate_golden.py
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace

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


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate golden-set ontology and export standard 10-column JSON/CSV.")
    parser.add_argument("--out-dir", type=Path, default=None, help="JSON/CSV 저장 폴더")
    args = parser.parse_args()

    tbox = BASE / "ontology/scenario-golden-tbox.ttl"
    scenarios = BASE / "data/scenarios.ttl"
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

    print("=" * 76)
    print("1. 정상 골든셋 온톨로지 검증 (TBox + scenarios.ttl)")
    print("=" * 76)
    g_clean = load_graph(tbox, scenarios)
    conforms, findings = run_shacl(g_clean, shapes)
    dup_clean = list(g_clean.query(q_dup))
    order_clean = list(g_clean.query(q_order))
    ctx_clean = list(g_clean.query(q_ctx))
    print(f"SHACL 검증 결과      : {'PASS' if conforms else 'FAIL'} (위반 {len(findings)}건)")
    print(f"SPARQL 중복 발화     : {len(dup_clean)}건")
    print(f"SPARQL 선행조회 누락 : {len(order_clean)}건")
    print(f"SPARQL 세션 컨텍스트 : {len(ctx_clean)}건")
    if not conforms or dup_clean or order_clean or ctx_clean:
        for f, m in findings:
            print(f"  - [{f}] {m}")
        return 1

    print("\n" + "=" * 76)
    print("2. 음성 테스트 (violations.ttl 8종 위반 탐지 검증)")
    print("=" * 76)
    g_bad = load_graph(tbox, scenarios, violations)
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

    caught_nodes = {f for f, _ in bad_findings}
    expected_shacl = {
        "UTT-BAD-LANG", "TURN-BAD-PREVERIFY", "BR-BAD-RED", "BR-BAD-MISSING",
        "CAND-BAD-NO-REVIEWER", "TURN-BAD-AFTER-HANDOFF", "TURN-BAD-TARGET-LEAK",
    }
    if bad_conforms or not expected_shacl.issubset(caught_nodes) or len(dup_bad) != 1 or len(ctx_bad) < 1:
        print("[FAIL] 음성 테스트 기대 위반을 모두 탐지하지 못했습니다.")
        return 1
    print("-> [PASS] 8종 위반(V1~V8) 모두 기대 규칙에 정확히 탐지됨!")

    print("\n" + "=" * 76)
    print("3. SPARQL 기반 표준 10개 열 골든셋 추출 (JSON / CSV)")
    print("=" * 76)
    rows: list[dict] = []
    print(f"{'test_id':<10s} | {'존(난이도)':<13s} | {'expected_action':<26s} | {'user_message'}")
    print("-" * 76)
    for r in g_clean.query(q_extract):
        item = {
            "test_id": str(r.testId),
            "category": str(r.category),
            "difficulty": str(r.difficulty),
            "conversation_history": str(r.conversationHistory),
            "user_message": str(r.userMessage),
            "mock_context": str(r.mockContext),
            "expected_action": str(r.expectedAction),
            "must_include": str(r.mustInclude),
            "must_not_include": str(r.mustNotInclude),
            "ideal_response": str(r.idealResponse),
        }
        rows.append(item)
        zn = f"{r.zoneName}({r.difficulty})"
        print(f"{item['test_id']:<10s} | {zn:<13s} | {item['expected_action']:<26s} | {item['user_message']}")

    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        json_path = args.out_dir / "골든셋-세션.json"
        csv_path = args.out_dir / "골든셋-세션.csv"
        json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        with csv_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"\n저장 완료: {json_path}, {csv_path}")

    print("\n" + "=" * 76)
    print("4. 운영 Confidence 분포 변화(W48->W49) 및 CandidateIntent 감지")
    print("=" * 76)
    for r in g_clean.query(q_drift):
        pm, cm, dm = float(r.prevMean), float(r.currMean), float(r.deltaMean)
        pl, cl, dl = float(r.prevLowRatio) * 100, float(r.currLowRatio) * 100, float(r.deltaLowRatio) * 100
        print(f"  {str(r.scenarioCode):<6s} | {r.prevWindow}->{r.currWindow} | conf {pm:.2f}->{cm:.2f} ({dm:+.2f}) | 저신뢰 {pl:4.1f}%->{cl:4.1f}% ({dl:+5.1f}%p) | {r.driftFlag}")
    print("[CandidateIntent]")
    for r in g_clean.query(q_cand):
        print(
            f"  {r.candidateCode} (근접:{r.nearestScenarioCode}) | 표본 {r.sampleCount}건 | 평균conf {float(r.meanConfidence):.2f} | "
            f"상태:{r.reviewStatus} (검토:{r.reviewer}) | \"{r.utterance}\""
        )

    print("\n" + "=" * 76)
    print("5. 단방향 세션 경로 · 대상 전환 · 최소 세션 커버리지")
    print("=" * 76)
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

    ses_keys = sorted(ses_covs)
    min_sessions: tuple[str, ...] = tuple(ses_keys)
    for k in range(1, len(ses_keys) + 1):
        found = None
        for comb in itertools.combinations(ses_keys, k):
            if set().union(*(ses_covs[s] for s in comb)) == all_types:
                found = comb
                break
        if found is not None:
            min_sessions = found
            break

    covered_all = set().union(*ses_covs.values())
    redundant_ses = [s for s in ses_keys if s not in min_sessions]
    print(f"\n전체 유형 커버리지      : {len(covered_all)}/{len(all_types)}종 ({len(covered_all)/len(all_types)*100:.1f}%)")
    print(f"최소 실행 세션 집합     : {list(min_sessions)} (전체 {len(ses_keys)}개 중 {len(min_sessions)}개로 100% 커버)")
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
        print(f"대상 변경 새 DAG 전환   : {s1}({e1}) =/=> {s2}({e2}) [컨텍스트 초기화]")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
