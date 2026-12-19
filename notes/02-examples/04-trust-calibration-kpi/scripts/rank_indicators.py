"""
행동 지표 중 AI 실패(A=0)와 가장 관련이 큰 지표를 찾는다.

입력
  data/behavior-indicators.ttl  지표 정의 (어떤 열이 어떤 행동인지). pyoxigraph 로 조회
  data/behavior-events.csv      에피소드별 행동 기록 + 정답 라벨 ai_fail
방법 (세 관점을 함께 본다)
  1) 단변량: 실패/정상 집단의 발생률, Fisher 정확 검정, Benjamini-Hochberg 보정
  2) 단일 지표 AUC: 지표 하나로 실패를 가를 때 5겹 교차검증 AUC
  3) 다변량: 표준화 로지스틱 회귀(L2) 계수 + 검증 셋 permutation importance
     (다른 지표와 겹치는 정보를 빼고도 남는 기여)
출력
  화면 표 + data/indicator-assessment.ttl (평가 결과를 PROV 와 함께 그래프로)
주의: 여기서 '유의'는 연관이지 원인이 아니다. 순위는 해석 판단의 후보이고, 채택은 사람이 한다.
필요 패키지: numpy, scipy, scikit-learn, pyoxigraph. 모든 값은 가상 데이터.
"""
import csv
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pyoxigraph as ox
from scipy.stats import false_discovery_control, fisher_exact
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASE = Path(__file__).resolve().parent.parent
TC = "https://example.org/trust-calibration#"
SEED = 7


def indicators():
    s = ox.Store()
    s.load(path=str(BASE / "data/behavior-indicators.ttl"), format=ox.RdfFormat.TURTLE)
    q = f"""PREFIX tc: <{TC}> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?i ?col ?label WHERE {{ ?i a tc:BehaviorIndicator ; tc:column ?col ; rdfs:label ?label }} ORDER BY ?col"""
    return [(r["i"].value.replace(TC, ""), r["col"].value, r["label"].value) for r in s.query(q)]


def main():
    inds = indicators()
    rows = list(csv.DictReader((BASE / "data/behavior-events.csv").open(encoding="utf-8")))
    cols = [c for _, c, _ in inds]
    X = np.array([[int(r[c]) for c in cols] for r in rows], dtype=float)
    y = np.array([int(r["ai_fail"]) for r in rows])
    print(f"에피소드 {len(y)}건, AI 실패 {y.sum()}건, 지표 {len(cols)}개\n")

    # 1) 단변량
    rate_f, rate_o, odds, pvals = [], [], [], []
    for j in range(len(cols)):
        x = X[:, j]
        a, b = int(((x == 1) & (y == 1)).sum()), int(((x == 0) & (y == 1)).sum())
        c, d = int(((x == 1) & (y == 0)).sum()), int(((x == 0) & (y == 0)).sum())
        o, p = fisher_exact([[a, b], [c, d]])
        rate_f.append(a / (a + b)); rate_o.append(c / (c + d)); odds.append(o); pvals.append(p)
    p_adj = false_discovery_control(pvals, method="bh")

    # 2) 단일 지표 AUC
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    single_auc = [cross_val_score(LogisticRegression(), X[:, [j]], y, cv=cv, scoring="roc_auc").mean()
                  for j in range(len(cols))]

    # 3) 다변량
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    full_auc = cross_val_score(model, X, y, cv=cv, scoring="roc_auc").mean()
    # permutation importance 를 5겹 각각의 검증 셋에서 구해 평균 (한 번 나눈 결과보다 안정적)
    pi, coefs = np.zeros(len(cols)), np.zeros(len(cols))
    for tr, te in cv.split(X, y):
        model.fit(X[tr], y[tr])
        coefs += model[-1].coef_[0] / cv.n_splits
        pi += permutation_importance(model, X[te], y[te], scoring="roc_auc", n_repeats=30,
                                     random_state=SEED).importances_mean / cv.n_splits
    coef = coefs

    order = sorted(range(len(cols)), key=lambda j: -pi[j])
    print(f"{'순위':>2}  {'지표':22} {'실패시':>6} {'정상시':>6} {'OR':>6} {'p(BH)':>8} {'단일AUC':>7} {'계수':>6} {'PI':>6}")
    for k, j in enumerate(order, 1):
        flag = "*" if p_adj[j] < 0.05 else " "
        print(f"{k:>3}{flag} {inds[j][2]:22} {rate_f[j]:6.1%} {rate_o[j]:6.1%} {odds[j]:6.2f} "
              f"{p_adj[j]:8.1e} {single_auc[j]:7.3f} {coef[j]:+6.2f} {pi[j]:6.3f}")
    print(f"\n  * BH 보정 p < 0.05   전체 모델 교차검증 AUC = {full_auc:.3f}")
    print("  OR>1 이면 실패 쪽에서 더 자주, OR<1 이면 정상 쪽에서 더 자주 나타남")

    # 그래프로 남기기
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    out = ["@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .",
           "@prefix prov: <http://www.w3.org/ns/prov#> .",
           f"@prefix tc:   <{TC}> .", "",
           "# 생성 파일: scripts/rank_indicators.py. 직접 고치지 않는다. 가상 데이터 분석 결과.", "",
           "tc:analysis_indicators a tc:IndicatorAnalysis ;",
           '    tc:target "ai_fail (A=0)" ;',
           f'    prov:endedAtTime "{now}"^^xsd:dateTime ;',
           f"    tc:modelAuc {full_auc:.4f} .", ""]
    for k, j in enumerate(order, 1):
        out += [f"tc:assessment_{cols[j]} a tc:IndicatorAssessment ;",
                f"    tc:assesses tc:{inds[j][0]} ; prov:wasGeneratedBy tc:analysis_indicators ;",
                f"    tc:rank {k} ; tc:rateWhenFail {rate_f[j]:.4f} ; tc:rateWhenOk {rate_o[j]:.4f} ;",
                f'    tc:pValueAdjusted "{p_adj[j]:.6g}"^^xsd:double ;',
                f"    tc:singleAuc {single_auc[j]:.4f} ; tc:permutationImportance {pi[j]:.4f} .", ""]
    (BASE / "data/indicator-assessment.ttl").write_text("\n".join(out), encoding="utf-8")
    print("\n→ data/indicator-assessment.ttl")


if __name__ == "__main__":
    main()
