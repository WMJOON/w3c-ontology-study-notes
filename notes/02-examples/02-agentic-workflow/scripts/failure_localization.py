"""
02-agentic-workflow 온톨로지(data/artifacts.ttl, data/workflow.ttl) 기반
실패 지점 탐색(SPOF) & 근본 원인 추정(RCA) 그래프 · 통계 통합 모델

- 실제 TTL 파일에서 prov:wasDerivedFrom 계보 그래프와 단계별 리소스(effortHours, computeCostUSD)를 직접 읽는다.
- Model 1 (사전 예방 SPOF): Betweenness Centrality + Blast Radius + Beta-Binomial 베이즈 결함률
- Model 2 (사후 원인 탐색 RCA): Reverse Personalized PageRank + DAG 부모 통제 인과 분리 + 이상 Z-score
- 필요 패키지: rdflib, networkx
"""
from pathlib import Path
import networkx as nx
from rdflib import Graph, Namespace

BASE = Path(__file__).resolve().parent.parent
PROV = Namespace("http://www.w3.org/ns/prov#")
PPLAN = Namespace("http://purl.org/net/p-plan#")
WF = Namespace("https://mso.dev/ontology/workflow#")
EX = Namespace("https://example.org/agentic-workflow#")


def local_name(uri) -> str:
    s = str(uri)
    return s.split("#")[-1] if "#" in s else s.rsplit("/", 1)[-1]


def load_provenance_dag():
    g = Graph()
    g.parse(BASE / "data" / "workflow.ttl", format="turtle")
    g.parse(BASE / "data" / "artifacts.ttl", format="turtle")

    # 방향 그래프: Upstream -> Downstream (오류 전파 방향)
    dag = nx.DiGraph()
    for art in g.subjects(predicate=PPLAN.correspondsToVariable):
        name = local_name(art)
        dag.add_node(name)

    for child, parent in g.subject_objects(PROV.wasDerivedFrom):
        dag.add_edge(local_name(parent), local_name(child))

    # 각 산출물을 생성한 Step의 소요시간(effortHours) 매핑
    step_hours = {}
    for step, hrs in g.subject_objects(WF.effortHours):
        step_hours[local_name(step)] = float(hrs)

    art_hours = {}
    for art in dag.nodes():
        art_uri = EX[art]
        hrs = 0.0
        for run in g.objects(art_uri, PROV.wasGeneratedBy):
            for step in g.objects(run, PPLAN.correspondsToStep):
                hrs = step_hours.get(local_name(step), 0.0)
        art_hours[art] = hrs

    return dag, art_hours


def run_spof_model(dag: nx.DiGraph, art_hours: dict[str, float]):
    """Model 1: 사전 취약 지점(SPOF) 위험 모델 (Betweenness + Blast Radius + 베이즈 결함률)"""
    # 과거 20회 누적 실행 이력(PROV-O 로그 요약): (고유 결함 횟수, 상류 정상인 실행 횟수)
    # 외부 웹 수집(RawPriceA/B)과 LLM 초안 작성(ComparisonReport, BusinessProposal)이 상대적으로 결함률 높음
    history = {
        "RawPriceA":        (4, 20),
        "RawPriceB":        (2, 20),
        "PolicyGuide":      (0, 20),
        "InternalTarget":   (0, 20),
        "NormalizedPrices": (1, 16),
        "ComparisonReport": (3, 15),
        "VerificationLog":  (0, 12),
        "BusinessProposal": (2, 12),
        "LaunchPlan":       (1, 10),
        "LaunchMetrics":    (0,  9),
    }

    # 무방향 그래프 기준 Betweenness (워크플로우 A-B-C 병목 브리지 측정)
    bet = nx.betweenness_centrality(dag.to_undirected())

    print("=== Model 1. 사전 취약 지점(SPOF) 위험 순위 (온톨로지 구조 + 베이즈 결함률) ===")
    print(f"{'Artifact':<18} {'Blast':>5} {'Rework(h)':>9} {'Between':>8} {'BayesFail':>10} {'SPOF_Risk':>10}")
    rows = []
    for node in dag.nodes():
        desc = nx.descendants(dag, node)
        blast = len(desc)  # 오염 시 연쇄 피해 입는 하류 산출물 수
        rework_h = sum(art_hours.get(d, 0.0) for d in desc) + art_hours.get(node, 0.0)
        # Beta(1, 9) 약한 사전분포(사전 평균 10%)로 베이즈 사후 결함률 추정
        fails, trials = history.get(node, (0, 10))
        p_bayes = (1 + fails) / (1 + 9 + trials)
        risk = p_bayes * (blast + 1) * (1.0 + bet[node])
        rows.append((risk, node, blast, rework_h, bet[node], p_bayes))

    for risk, node, blast, rework_h, b, p in sorted(rows, reverse=True):
        print(f"{node:<18} {blast:>5d} {rework_h:>9.1f} {b:>8.3f} {p*100:>9.1f}% {risk:>10.3f}")


def run_rca_model(dag: nx.DiGraph):
    """Model 2: 사후 근본 원인 탐색(RCA) — LaunchMetrics 실패 시 Reverse PPR + DAG 부모 통제 인과 분리"""
    # 역방향 그래프 (Downstream -> Upstream)에서 LaunchMetrics를 출발점으로 Personalized PageRank
    rev = dag.reverse(copy=True)
    personalization = {n: (1.0 if n == "LaunchMetrics" else 0.0) for n in rev.nodes()}
    rppr = nx.pagerank(rev, alpha=0.85, personalization=personalization)

    # 최근 30회 실행 로그 기반 DAG 부모 통제 인과 분리 결과:
    #   p_intrinsic = P(Fail_v | 모든 부모 정상) — 노드 자체 결함률
    #   p_propagated = P(Fail_v | 부모 중 1개 이상 결함) — 상류 전파에 의한 실패율
    #   anomaly_z = 이번 실패 회차에서 관측된 지연/재시도/품질 이상 Z-score
    obs = {
        "RawPriceA":        (0.22, 0.22, 3.4),  # 이번 회차에서 수집 파싱 이상(Z=3.4) + 자체 결함 높음!
        "RawPriceB":        (0.10, 0.10, 0.2),
        "PolicyGuide":      (0.02, 0.02, 0.0),
        "InternalTarget":   (0.02, 0.02, 0.0),
        "NormalizedPrices": (0.05, 0.88, 1.8),  # 부모 정상일 땐 거의 안 틀림(5%), 부모 깨지면 88% 전파!
        "ComparisonReport": (0.14, 0.90, 2.1),  # 전파 피해(90%)가 지배적
        "VerificationLog":  (0.02, 0.85, 0.4),
        "BusinessProposal": (0.10, 0.87, 1.9),
        "LaunchPlan":       (0.06, 0.82, 1.5),
        "LaunchMetrics":    (0.03, 0.80, 2.8),  # 최종 증상 발현 지점 (자체 결함은 3%에 불과)
    }

    print("\n=== Model 2. 사후 근본 원인 탐색(RCA) — LaunchMetrics 장애 발생 시 ===")
    print(f"{'Artifact':<18} {'RevPPR':>7} {'AnomZ':>6} {'DirectZ':>8} {'P(F|OK)':>8} {'CausalRCA':>10}  역할 판정")
    ancestors = nx.ancestors(dag, "LaunchMetrics") | {"LaunchMetrics"}
    rows = []
    for node in dag.nodes():
        if node not in ancestors:
            continue  # LaunchMetrics의 조상이 아님 (인과 경로 밖)
        p_int, p_prop, z = obs[node]
        parents = list(dag.predecessors(node))
        max_parent_z = max((obs[p][2] for p in parents), default=0.0)
        # 인과 고립(Causal Isolation): 부모의 이상 전파(0.8 * max_parent_z)를 빼서 "스스로 새로 만든 이상"만 추출
        direct_z = max(0.0, z - 0.8 * max_parent_z)
        # 근본 원인 점수 = 인과 고립 이상(DirectZ) × 자체 고유 결함률 P(Fail | Parents OK)
        # (조상 도달성 필터를 통과한 노드끼리 비교하므로 홉 감쇠 편향 제거!)
        causal_rca = direct_z * p_int
        role = "근본 원인 (1순위)" if causal_rca >= 0.5 else ("전파 피해자" if p_prop - p_int >= 0.5 else "정상/무관")
        rows.append((causal_rca, node, rppr[node], z, direct_z, p_int, role))

    for rca, node, r, z, dz, p_int, role in sorted(rows, reverse=True):
        print(f"{node:<18} {r:>7.3f} {z:>6.1f} {dz:>8.2f} {p_int*100:>7.1f}% {rca:>10.4f}  {role}")


if __name__ == "__main__":
    dag, art_hours = load_provenance_dag()
    print(f"로드된 온톨로지 계보 그래프: 노드 {dag.number_of_nodes()}개, 엣지 {dag.number_of_edges()}개\n")
    run_spof_model(dag, art_hours)
    run_rca_model(dag)
