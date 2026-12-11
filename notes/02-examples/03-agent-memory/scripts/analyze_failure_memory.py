"""
03-agent-memory 실패 기억 그래프 · 통계 분석 스크립트
- 실제 data/memories.ttl + ontology/memory-tbox.ttl을 rdflib으로 읽어
  1) SHACL 검증 (pyshacl)
  2) SPARQL 3종 실행 (실패 유발 결정 역추적 · 미회고 조치 탐지 · 릴리스 유효성 점검)
  3) 그래프·통계 분석:
     - 실패 인과 그래프 중심성 (연쇄 파급 이슈 수 · 누적 손실 분 · Betweenness)
     - 컴포넌트별 베이즈 재발 위험률 (Beta-Binomial)
     - 기억 승격 퍼널 건전성 (IN -> TS -> EP -> PT -> PR)
- 필요 패키지: rdflib, networkx (선택: pyshacl)
"""
from pathlib import Path
import networkx as nx
from rdflib import Graph, Namespace, RDF

BASE = Path(__file__).resolve().parent.parent
WM = Namespace("https://mso.dev/ontology/work-memory#")
RDFS = Namespace("http://www.w3.org/2000/01/rdf-schema#")


def local_name(uri) -> str:
    s = str(uri)
    return s.split("#")[-1] if "#" in s else s.rsplit("/", 1)[-1]


def main():
    g = Graph()
    g.parse(BASE / "ontology" / "memory-tbox.ttl", format="turtle")
    g.parse(BASE / "data" / "workflow-steps.ttl", format="turtle")
    g.parse(BASE / "data" / "memories.ttl", format="turtle")

    # 1. SHACL 검증
    try:
        from pyshacl import validate
        shapes = Graph().parse(BASE / "shapes" / "memory-shapes.ttl", format="turtle")
        conforms, _, report_text = validate(g, shacl_graph=shapes, inference="rdfs")
        print(f"=== 1. SHACL 검증 (RDFS 추론 포함): {'PASS' if conforms else 'FAIL'} ===")
        if not conforms:
            print(report_text)
    except ImportError:
        print("=== 1. SHACL 검증: pyshacl 미설치로 생략 ===")

    # 2. SPARQL 3종 실행
    print("\n=== 2. SPARQL 실패 기억 조회 ===")
    for rq in sorted((BASE / "queries").glob("*.rq")):
        print(f"\n[{rq.name}]")
        res = g.query(rq.read_text(encoding="utf-8"))
        for row in res:
            vals = [local_name(v) if str(v).startswith("http") else str(v) for v in row]
            print("  " + " | ".join(vals))

    # 3. 그래프 · 통계 분석 (실패 유발 결정 위험도 + 컴포넌트 베이즈 재발률 + 기억 승격 퍼널)
    print("\n=== 3. 실패 기억 그래프 · 통계 분석 ===")
    # 인과 그래프: Cause -> Effect (causedBy 역방향)
    causal_g = nx.DiGraph()
    downtime = {}
    comp_map = {}
    type_map = {}
    for s in g.subjects(RDF.type, None):
        name = local_name(s)
        for t in g.objects(s, RDF.type):
            tname = local_name(t)
            if tname in ("UserDecision", "AgentDecision", "IssueNote", "TroubleShooting", "Episode", "Pattern", "Principle", "ReleaseNote"):
                type_map[name] = tname
                causal_g.add_node(name)
        for d in g.objects(s, WM.downtimeMin):
            downtime[name] = int(d)
        for c in g.objects(s, WM.component):
            comp_map[name] = str(c)

    for effect, cause in g.subject_objects(WM.causedBy):
        causal_g.add_edge(local_name(cause), local_name(effect))

    # 3-1. 실패 유발 결정 파급력 (전이 도달성)
    print("\n[3-1. 결정별 연쇄 실패 파급력 (causedBy+)]")
    for node, tname in sorted(type_map.items()):
        if tname not in ("AgentDecision", "UserDecision"):
            continue
        desc = [n for n in nx.descendants(causal_g, node) if type_map.get(n) == "IssueNote"]
        loss = sum(downtime.get(i, 0) for i in desc)
        print(f"  {node:<8} ({tname:<13}, comp={comp_map.get(node,'-'):<9}): 유발 이슈={len(desc)}건 {sorted(desc)}, 총 손실={loss}분")

    # 3-2. 컴포넌트별 베이즈 이슈 재발 위험률 (Beta(1, 5) 사전분포, 총 10회 배포/실행 가정)
    print("\n[3-2. 컴포넌트별 베이즈 이슈 발생률 (Beta(1, 5) 사전 + 관측 이슈 수 / 10회)]")
    comp_issues = {"crawler": 0, "extractor": 0, "validator": 0}
    comp_loss = {"crawler": 0, "extractor": 0, "validator": 0}
    for node, tname in type_map.items():
        if tname == "IssueNote":
            c = comp_map.get(node, "other")
            comp_issues[c] = comp_issues.get(c, 0) + 1
            comp_loss[c] = comp_loss.get(c, 0) + downtime.get(node, 0)
    for c, cnt in sorted(comp_issues.items(), key=lambda x: x[1], reverse=True):
        p_bayes = (1 + cnt) / (1 + 5 + 10)
        print(f"  {c:<10}: 이슈 {cnt}건 (총 손실 {comp_loss[c]:3d}분) -> 베이즈 사후 장애 확률 = {p_bayes*100:.1f}%")

    # 3-3. 기억 승격 퍼널 (IN -> TS -> EP -> PT -> PR)
    n_in = sum(1 for t in type_map.values() if t == "IssueNote")
    n_ts = sum(1 for t in type_map.values() if t == "TroubleShooting")
    n_ts_with_ep = len({local_name(ts) for ts, _ in g.subject_objects(WM.analyzedIn) if type_map.get(local_name(ts)) == "TroubleShooting"})
    n_ep = sum(1 for t in type_map.values() if t == "Episode")
    n_pt = sum(1 for t in type_map.values() if t == "Pattern")
    n_pr = sum(1 for t in type_map.values() if t == "Principle")
    print("\n[3-3. 실패 기억 승격 퍼널 (IN -> TS -> EP -> PT -> PR)]")
    print(f"  이슈(IN) {n_in}건 -> 조치(TS) {n_ts}건 ({n_ts/n_in*100:.0f}%) -> 회고 연결 TS {n_ts_with_ep}/{n_ts}건 ({n_ts_with_ep/n_ts*100:.0f}%) -> EP {n_ep}건 -> PT {n_pt}건 -> PR {n_pr}건")


if __name__ == "__main__":
    main()
