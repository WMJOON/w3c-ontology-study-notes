"""
워크플로 실행 이력 그래프 점검
  1) SHACL (rdflib + pyshacl): 정상 데이터 PASS, workflow-bad-examples.ttl 위반 적발
  2) 저장된 KPI(data/workflow-kpis.ttl)와 로그에서 다시 계산한 값 대조, 로그 SHA-256 대조
  3) SPARQL 07~11 (pyoxigraph 파생 저장소)
필요 패키지: rdflib, pyshacl, pyoxigraph. 모든 수치는 가상 데이터.
"""
from pathlib import Path

import pyoxigraph as ox
from pyshacl import validate
from rdflib import Graph

from workflow_lib import BASE, kpis, load, log_sha256, slices

MEMORY_TBOX = BASE.parent / "03-agent-memory/ontology/memory-tbox.ttl"
GOOD = [BASE / "ontology/tc-tbox.ttl", BASE / "ontology/workflow-tbox.ttl", MEMORY_TBOX,
        BASE / "data/workflow-definition.ttl", BASE / "data/workflow-metrics.ttl",
        BASE / "data/workflow-kpis.ttl", BASE / "data/workflow-traces.ttl",
        BASE / "data/workflow-optimization.ttl"]
BAD = BASE / "data/workflow-bad-examples.ttl"
SHAPES = [BASE / "shapes/workflow-shapes.ttl", BASE / "shapes/tc-shapes.ttl"]
QUERIES = ["07-실패_최초오류_역추적.rq", "08-재작업_루프_탐지.rq", "09-산출물_하류_영향.rq",
           "10-정책개정_근거_역추적.rq", "11-계산조건_점검.rq"]
NS = {"https://example.org/trust-calibration#": "tc:", "https://example.org/workflow-optimization#": "wf:",
      "https://mso.dev/ontology/work-memory#": "wm:"}


def short(t):
    if t is None:
        return "-"
    v = t.value if hasattr(t, "value") else str(t)
    for k, p in NS.items():
        v = v.replace(k, p)
    return v


def graph(files):
    g = Graph()
    for f in files:
        g.parse(f, format="turtle")
    return g


def shacl(files):
    ok, rep, _ = validate(graph(files), shacl_graph=graph(SHAPES), allow_warnings=True)
    q = """PREFIX sh: <http://www.w3.org/ns/shacl#>
    SELECT DISTINCT ?node ?msg WHERE { ?r sh:result ?x . ?x sh:focusNode ?node ; sh:resultMessage ?msg . } ORDER BY ?node"""
    return ok, [(short(n), str(m)) for n, m in rep.query(q)]


def stored_kpis():
    s = ox.Store()
    s.load(path=str(BASE / "data/workflow-kpis.ttl"), format=ox.RdfFormat.TURTLE)
    q = """PREFIX tc: <https://example.org/trust-calibration#>
    SELECT ?r ?n ?d ?reason WHERE { ?r a tc:MetricResult .
      OPTIONAL { ?r tc:numerator ?n ; tc:denominator ?d } OPTIONAL { ?r tc:undefinedReason ?reason } }"""
    out = {}
    for row in s.query(q):
        key = row["r"].value.split("#kpi_")[1]
        out[key] = ((float(row["n"].value), int(row["d"].value)) if row["n"] is not None
                    else (row["reason"].value,))
    return out


def recompute_mismatches():
    runs = load()
    stored = stored_kpis()
    bad = []
    for name, rs in slices(runs).items():
        for k, v in kpis(rs).items():
            key = f"{k}_{name}"
            exp = v if len(v) == 1 else ((float(v[0]), v[1]) if v[1] else ("분모가 0이면 미정의, 0%로 대체하지 않음",))
            got = stored.get(key)
            if got is None or (len(exp) == 2 and abs(exp[0] - got[0]) > 1e-6) or exp[-1] != got[-1] and len(exp) == 2 \
                    or (len(exp) == 1 and got != exp):
                bad.append((key, exp, got))
    return len(stored), bad


def store():
    s = ox.Store()
    for f in GOOD:
        s.load(path=str(f), format=ox.RdfFormat.TURTLE)
    return s


def run_query(s, name):
    res = s.query((BASE / "queries" / name).read_text(encoding="utf-8"))
    vars_ = [v.value for v in res.variables]
    return vars_, [[row[v] for v in vars_] for row in res]


def main():
    ok, msgs = shacl(GOOD)
    print(f"[SHACL] 정상 데이터: {'PASS' if ok else 'FAIL'}")
    for n, m in msgs:
        print(f"  ✗ {n:34} {m}")
    ok, msgs = shacl(GOOD + [BAD])
    print(f"\n[SHACL] 정상 + workflow-bad-examples.ttl: {'PASS' if ok else 'FAIL'}")
    for n, m in msgs:
        print(f"  ✗ {n:34} {m}")

    sha = log_sha256()
    logged = (BASE / "data/workflow-kpis.ttl").read_text(encoding="utf-8").count(sha)
    n, bad = recompute_mismatches()
    print(f"\n[KPI] 저장 {n}개, 로그에서 다시 계산한 값과 불일치 {len(bad)}건, 로그 SHA-256 일치 {'예' if logged else '아니오'}")
    for b in bad[:10]:
        print("  ✗", b)

    s = store()
    for name in QUERIES:
        vars_, rows = run_query(s, name)
        print(f"\n[{name[:2]}] {name[3:-3]}  ({len(rows)}행)")
        print("  " + " | ".join(vars_))
        for r in rows[:14]:
            print("  " + " | ".join(short(x) for x in r))
        if len(rows) > 14:
            print(f"  … {len(rows) - 14}행 더")


if __name__ == "__main__":
    main()
