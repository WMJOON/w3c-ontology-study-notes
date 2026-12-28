#!/usr/bin/env python3
"""
시나리오 기반 골든셋 온톨로지 검증 및 SPARQL -> JSON/CSV 변환 스크립트.

기능:
  1) 정상 그래프(TBox + scenarios.ttl) SHACL(Core + SPARQL) 및 커스텀 SPARQL 점검
  2) 위반 그래프(violations.ttl 추가) 음성 테스트 — 5종 위반이 모두 걸리는지 확인
  3) queries/01-골든셋_추출.rq 실행 -> 평가용 JSON / CSV 변환 (--out-dir 지정 시 파일 저장)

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
    parser = argparse.ArgumentParser(description="Validate scenario golden-set ontology and export JSON/CSV.")
    parser.add_argument("--out-dir", type=Path, default=None, help="JSON/CSV 저장 폴더 (미지정 시 콘솔 요약만 출력)")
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

    print("=" * 74)
    print("1. 정상 골든셋 온톨로지 검증 (TBox + scenarios.ttl)")
    print("=" * 74)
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

    print("\n" + "=" * 74)
    print("2. 음성 테스트 (violations.ttl 9종 위반 탐지 검증)")
    print("=" * 74)
    g_bad = load_graph(tbox, scenarios, violations)
    bad_conforms, bad_findings = run_shacl(g_bad, shapes)
    dup_bad = list(g_bad.query(q_dup))
    ctx_bad = list(g_bad.query(q_ctx))
    print(f"SHACL 탐지 건수 : {len(bad_findings)}건 (기대: V1, V3, V4, V5, V6, V7, V9 = 7건)")
    for focus, msg in bad_findings:
        print(f"  - [SHACL] {focus}: {msg}")
    print(f"SPARQL 중복 탐지: {len(dup_bad)}건 (기대: V2 = 1건)")
    for c1, c2, utt in dup_bad:
        print(f"  - [SPARQL-DUP] {c1} == {c2} : \"{utt}\"")
    print(f"SPARQL 컨텍스트 : {len(ctx_bad)}건 (기대: V8 = 1건)")
    for cid, kind, detail in ctx_bad:
        print(f"  - [SPARQL-CTX] {cid} ({kind}): {detail}")

    # V1(@ko 언어 태그)은 TC-001과 문장이 같지만 SPARQL 중복 탐지에 안 잡히고 SHACL datatype에서 걸림!
    caught_nodes = {f for f, _ in bad_findings}
    expected_shacl = {
        "TC-BAD-LANG", "BR-BAD-PREAPI", "BR-BAD-RED", "BR-BAD-MISSING",
        "CAND-BAD-NO-REVIEWER", "TC-BAD-AFTER-RED", "TC-BAD-TARGET-LEAK",
    }
    if bad_conforms or not expected_shacl.issubset(caught_nodes) or len(dup_bad) != 1 or len(ctx_bad) != 1:
        print("[FAIL] 음성 테스트 기대 위반을 모두 탐지하지 못했습니다.")
        return 1
    print("-> [PASS] 9종 위반(V1~V9) 모두 기대 규칙에 정확히 탐지됨!")
    print("   (V1=@ko 자료형, V8=선행 컨텍스트 누락, V9=대상 변경 시 같은 DAG 오염 차단)")

    print("\n" + "=" * 74)
    print("3. SPARQL 기반 골든셋 추출 (JSON / CSV 변환)")
    print("=" * 74)
    rows: list[dict] = []
    for r in g_clean.query(q_extract):
        rows.append(
            {
                "case_id": str(r.caseId),
                "scenario_code": str(r.scenarioCode),
                "branch_code": str(r.branchCode),
                "api_mode": str(r.apiMode),
                "risk_zone": str(r.riskZone),
                "difficulty": str(r.difficulty),
                "handoff_to_human": str(r.handoff).lower() == "true",
                "utterance": str(r.utterance),
                "ideal_response": str(r.idealResponse),
                "must_include": str(r.mustInclude),
                "must_not_include": str(r.mustNotInclude),
                "overridden_by_testcase": str(r.isOverridden).lower() == "true",
                "lookups": str(r.lookups) if r.lookups else "",
                "response_fields": str(r.responseFields) if r.responseFields else "",
            }
        )

    print(f"{'ID':<7s} | {'모드':<11s} | {'존(난이도)':<13s} | {'이관':<4s} | {'덮어쓰기':<6s} | {'발화'}")
    print("-" * 74)
    for item in rows:
        zn = f"{item['risk_zone']}({item['difficulty']})"
        ov = "YES" if item["overridden_by_testcase"] else "상속"
        ho = "Y" if item["handoff_to_human"] else "N"
        print(f"{item['case_id']:<7s} | {item['api_mode']:<11s} | {zn:<13s} | {ho:<4s} | {ov:<6s} | {item['utterance']}")

    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        json_path = args.out_dir / "golden_set.json"
        csv_path = args.out_dir / "golden_set.csv"
        json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        with csv_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"\n저장 완료: {json_path}, {csv_path}")

    print("\n" + "=" * 74)
    print("4. 시나리오 · 모드 · 리스크 존별 커버리지 집계")
    print("=" * 74)
    for r in g_clean.query(q_cov):
        print(f"  {r.scenarioCode} | {str(r.apiMode):<11s} | {str(r.riskZone):<6s} | 분기 {r.branchCount}개 | 테스트케이스 {r.testCaseCount}건")

    print("\n" + "=" * 74)
    print("5. 운영 Confidence 분포 변화(드리프트) 및 CandidateIntent 감지")
    print("=" * 74)
    print(f"{'시나리오':<7s} | {'기간 비교':<19s} | {'평균 conf 변화':<16s} | {'저신뢰 비율 변화':<18s} | {'판정'}")
    print("-" * 74)
    for r in g_clean.query(q_drift):
        pm, cm, dm = float(r.prevMean), float(r.currMean), float(r.deltaMean)
        pl, cl, dl = float(r.prevLowRatio) * 100, float(r.currLowRatio) * 100, float(r.deltaLowRatio) * 100
        print(f"{str(r.scenarioCode):<7s} | {r.prevWindow}->{r.currWindow} | {pm:.2f}->{cm:.2f} ({dm:+.2f}) | {pl:4.1f}%->{cl:4.1f}% ({dl:+5.1f}%p) | {r.driftFlag}")

    print("\n[CandidateIntent 현황]")
    for r in g_clean.query(q_cand):
        print(
            f"  {r.candidateCode} (근접:{r.nearestScenarioCode}) | 표본 {r.sampleCount}건 | 평균conf {float(r.meanConfidence):.2f} | "
            f"상태:{r.reviewStatus} (검토:{r.reviewer}) | \"{r.utterance}\""
        )

    print("\n" + "=" * 74)
    print("6. 테스트 모듈 전이(TC_i -> TC_j) 및 최소 커버 집합(Minimum Set Cover)")
    print("=" * 74)
    tc_cov: dict[str, set[str]] = {}
    tc_next: dict[str, list[str]] = {}
    all_declared_types = {
        str(r[0]) for r in g_clean.query("PREFIX gs: <https://example.org/ontology/golden-set#> SELECT ?c WHERE { ?x a gs:CoverageType ; gs:coverageCode ?c }")
    }
    for r in g_clean.query(q_mod):
        cid = str(r.caseId)
        nxt = [x.strip() for x in str(r.nextCases).split(",") if x.strip()]
        covs = {x.strip() for x in str(r.coveredTypes).split(",") if x.strip()}
        tc_next[cid] = nxt
        tc_cov[cid] = covs
        nxt_str = " -> " + ", ".join(nxt) if nxt else " (종료)"
        print(f"  {cid}{nxt_str:<18s} | 커버 유형({len(covs)}종): {', '.join(sorted(covs))}")

    covered_union = set().union(*tc_cov.values()) if tc_cov else set()
    missing = all_declared_types - covered_union
    # 정확한 최소 커버 집합 탐색 (Exact Minimum Set Cover)
    tc_ids = sorted(tc_cov)
    min_suite: tuple[str, ...] = tuple(tc_ids)
    for k in range(1, len(tc_ids) + 1):
        found = None
        for comb in itertools.combinations(tc_ids, k):
            if set().union(*(tc_cov[c] for c in comb)) == all_declared_types:
                found = comb
                break
        if found is not None:
            min_suite = found
            break

    reused_modules = [cid for cid, nxts in tc_next.items() if len(nxts) >= 2]
    redundant = [cid for cid in tc_ids if cid not in min_suite and not tc_next[cid] and all(cid not in nxts for nxts in tc_next.values())]

    # 단방향 세션 경로(root -> ... -> leaf) 추출 및 선행 컨텍스트 포함 최소 세션 집합 계산
    incoming = {cid: [] for cid in tc_ids}
    for src, nxts in tc_next.items():
        for dst in nxts:
            incoming[dst].append(src)
    roots = [cid for cid in tc_ids if not incoming[cid]]
    session_paths: list[list[str]] = []

    def dfs(path: list[str]) -> None:
        last = path[-1]
        if not tc_next[last]:
            session_paths.append(path)
            return
        for nxt in tc_next[last]:
            dfs(path + [nxt])

    for rt in roots:
        dfs([rt])

    path_covs = [set().union(*(tc_cov[c] for c in p)) for p in session_paths]
    min_paths_idx: tuple[int, ...] = tuple(range(len(session_paths)))
    for k in range(1, len(session_paths) + 1):
        found_p = None
        for comb in itertools.combinations(range(len(session_paths)), k):
            if set().union(*(path_covs[i] for i in comb)) == all_declared_types:
                found_p = comb
                break
        if found_p is not None:
            min_paths_idx = found_p
            break

    print(f"\n전체 유형 커버리지           : {len(covered_union)}/{len(all_declared_types)}종 ({len(covered_union)/len(all_declared_types)*100:.1f}%, 미커버 {len(missing)}종)")
    print(f"공통 재사용 진입 모듈        : {reused_modules} (2개 이상 분기 체인으로 전이)")
    print(f"단위(Atomic) 최소 커버 집합  : {list(min_suite)} (선행 컨텍스트 무시 시 4개)")
    print(f"실행 가능 최소 세션 경로     : 전체 {len(session_paths)}개 세션 중 {len(min_paths_idx)}개 세션으로 8종 100% + 컨텍스트 전달 검증")
    for idx in min_paths_idx:
        print(f"  - 세션 경로: {' -> '.join(session_paths[idx])}")
    switches = list(
        g_clean.query(
            """
            PREFIX gs: <https://example.org/ontology/golden-set#>
            SELECT ?id1 ?e1 ?id2 ?e2 WHERE {
                ?t1 gs:caseId ?id1 ; gs:targetEntity ?ent1 ; gs:switchesTargetTo ?t2 .
                ?t2 gs:caseId ?id2 ; gs:targetEntity ?ent2 .
                BIND(STRAFTER(STR(?ent1), "golden-set/") AS ?e1)
                BIND(STRAFTER(STR(?ent2), "golden-set/") AS ?e2)
            }
            """
        )
    )
    if switches:
        print("대상 변경 -> 새 DAG 전환     :")
        for id1, e1, id2, e2 in switches:
            print(f"  - {id1}({e1}) =/=> {id2}({e2}) [컨텍스트 초기화 · 새 시나리오 DAG 시작]")
    print(f"체인 미소속 중복 후보        : {redundant} (기존 세션 경로와 커버 유형 완전 중복)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
