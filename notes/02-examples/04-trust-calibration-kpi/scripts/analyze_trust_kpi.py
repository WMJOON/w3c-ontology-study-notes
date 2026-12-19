"""
04-trust-calibration-kpi 통합 분석 스크립트
1) SHACL 품질 게이트 (rdflib + pyshacl)
   - 정상 데이터가 통과하는지
   - data/bad-examples.ttl 을 넣으면 4가지 위반을 잡는지
2) SPARQL 6종 (pyoxigraph 파생 저장소에서 조회)
   - 01 지표 재계산 → 저장된 MetricResult 와 대조 (Constraint 적용)
   - 02 미확인 판단 · 03 개입 출발 해석 역추적 · 04 정의 버전 유효성 · 05 해석 규칙 승격 후보 · 06 이벤트 정의 변경 영향
3) 같은 정의 버전 안에서 MetricResult 이전 대비 델타
필요 패키지: rdflib, pyshacl, pyoxigraph. 모든 수치는 가상 데이터.
"""
from decimal import Decimal
from pathlib import Path

import pyoxigraph as ox
from pyshacl import validate
from rdflib import Graph

BASE = Path(__file__).resolve().parent.parent
TC = "https://example.org/trust-calibration#"
GOOD = [BASE / "ontology/tc-tbox.ttl", BASE / "data/metrics.ttl",
        BASE / "data/episodes.ttl", BASE / "data/judgments.ttl",
        BASE / "data/analytics-catalog.ttl", BASE / "data/analytics-runs.ttl"]
BAD = BASE / "data/bad-examples.ttl"
SHAPES = BASE / "shapes/tc-shapes.ttl"


def short(term) -> str:
    if term is None:
        return "-"
    v = term.value if hasattr(term, "value") else str(term)
    return v.replace(TC, "tc:").replace("http://www.w3.org/ns/prov#", "prov:")


def rdflib_graph(files) -> Graph:
    g = Graph()
    for f in files:
        g.parse(f, format="turtle")
    return g


def shacl(files, title):
    conforms, report, _ = validate(rdflib_graph(files), shacl_graph=rdflib_graph([SHAPES]),
                                   allow_warnings=True)
    print(f"\n[SHACL] {title}: {'PASS' if conforms else 'FAIL'}")
    if not conforms:
        q = """
        PREFIX sh: <http://www.w3.org/ns/shacl#>
        SELECT DISTINCT ?node ?msg WHERE { ?r sh:result ?x . ?x sh:focusNode ?node ; sh:resultMessage ?msg . }
        ORDER BY ?node"""
        for node, msg in report.query(q):
            print(f"  ✗ {short(node):26} {msg}")
    return conforms


def store(files) -> ox.Store:
    s = ox.Store()
    for f in files:
        s.load(path=str(f), format=ox.RdfFormat.TURTLE)
    return s


def run(s, name):
    text = (BASE / "queries" / name).read_text(encoding="utf-8")
    res = s.query(text)
    vars_ = [v.value for v in res.variables]
    return vars_, [[row[v] for v in vars_] for row in res]


def num(t):
    return None if t is None else Decimal(t.value)


def ratio(n, d):
    return None if d == 0 else (Decimal(n) / Decimal(d)).quantize(Decimal("0.0001"))


def main():
    # ── 1. SHACL ──
    shacl(GOOD, "정상 데이터")
    shacl(GOOD + [BAD], "정상 + bad-examples.ttl")

    s = store(GOOD)

    # ── 2-01. 재계산과 Constraint ──
    print("\n[01] 에피소드에서 다시 센 값 (Constraint 적용)")
    _, rows = run(s, "01-지표_재계산.rq")
    recomputed = {}
    print(f"  {'set':8} {'n':>4} {'수용률':>7} {'H없음':>5} {'RAIR v1.0':>14} {'RAIR v1.1':>14} {'RSR':>14}")
    for st, n, acc, miss, rd, rn, ld, ln, sd, sn in rows:
        n, acc, miss, rd, rn, ld, ln, sd, sn = (int(x.value) for x in (n, acc, miss, rd, rn, ld, ln, sd, sn))
        def fmt(k, nu, de):
            if miss > 0:
                recomputed[(short(st), k)] = "계산 불가"
                return "계산 불가"
            r = ratio(nu, de)
            recomputed[(short(st), k)] = r if r is not None else "미정의"
            return f"{nu}/{de}={r:.2%}" if r is not None else "미정의(분모0)"
        print(f"  {short(st):8} {n:>4} {acc/n:>7.1%} {miss:>5} {fmt('rair', rn, rd):>14} {fmt('rair11', ln, ld):>14} {fmt('rsr', sn, sd):>14}")

    print("\n  저장된 MetricResult 와 대조")
    q = f"""PREFIX tc: <{TC}>
    SELECT ?r ?set ?def ?v ?reason WHERE {{
      ?r a tc:MetricResult ; tc:fromSet ?set ; tc:definition ?def .
      OPTIONAL {{ ?r tc:value ?v }} OPTIONAL {{ ?r tc:undefinedReason ?reason }} }} ORDER BY ?r"""
    mismatch = 0
    for row in s.query(q):
        d = row["def"].value
        key = (short(row["set"]), "rair11" if d.endswith("rair_v1_1") else "rair" if "rair" in d else "rsr")
        exp = recomputed.get(key)
        got = num(row["v"]) if row["v"] is not None else "계산 불가"
        ok = (exp == got) if not isinstance(exp, Decimal) else (isinstance(got, Decimal) and abs(exp - got) < Decimal("0.0001"))
        mismatch += not ok
        print(f"  {'✓' if ok else '✗'} {short(row['r']):18} 저장={got!s:10} 재계산={exp!s}")
    print(f"  불일치 {mismatch}건")

    # ── 2-02 ~ 05 ──
    for name, title in [("02-미확인_판단_탐지.rq", "[02] 사후 결과가 나왔는데 아직 Open 인 판단"),
                        ("03-개입_출발_해석_역추적.rq", "[03] 개입 결과 → 출발 해석 역추적"),
                        ("04-정의버전_유효성_점검.rq", "[04] 정의 버전 변경 뒤 유효성"),
                        ("05-해석규칙_승격_후보.rq", "[05] 해석 규칙 승격 후보"),
                        ("06-이벤트정의_변경_영향.rq", "[06] 이벤트 정의 변경 뒤 옛 정의로 조회한 leaf")]:
        vars_, rows = run(s, name)
        print(f"\n{title}")
        print("  " + " | ".join(vars_))
        for r in rows:
            print("  " + " | ".join(short(x) for x in r))

    # ── 3. 델타 ──
    print("\n[델타] 같은 정의 버전 안에서 이전 MetricResult 대비")
    q = f"""PREFIX tc: <{TC}>
    SELECT ?r ?v ?prev ?pv ?d1 ?d2 ?inv WHERE {{
      ?r tc:previousResult ?prev ; tc:value ?v ; tc:definition ?d1 .
      ?prev tc:value ?pv ; tc:definition ?d2 .
      OPTIONAL {{ ?r tc:invalidatedBy ?inv }} }} ORDER BY ?r"""
    for row in s.query(q):
        same = row["d1"] == row["d2"]
        d = (num(row["v"]) - num(row["pv"])) * 100
        note = "" if row["inv"] is None else f"  ※ {short(row['inv'])} 에서 무효화된 결과"
        print(f"  {short(row['r']):16} {num(row['pv']):.2%} → {num(row['v']):.2%}  "
              f"{'Δ ' + format(d, '+.2f') + 'pp' if same else '정의 버전 다름: 비교 불가'}{note}")


if __name__ == "__main__":
    main()
