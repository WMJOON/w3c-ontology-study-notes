"""
행동 지표 중 어떤 것이 추정 대상과 가장 연관되는지 순위를 낸다.
추정 대상을 둘로 나눈다 (AI 실패 ≠ 과잉 의존).

  A1  AI 실패 (A=0), 모든 지표           사후 라벨링·오프라인 분석용. 결정 뒤 행동까지 씀
  A2  AI 실패 (A=0), 결정 전 지표만       실시간 예측 후보. 결정 순간·결정 뒤 행동은 누수라 뺌
  B   과잉 의존 (A=0 중 그대로 수용), 결정 전 지표만
      AI가 틀린 에피소드만 놓고, 사용자가 걸러냈는지 그대로 받았는지를 가른다.
      AI가 자주 틀려도 사용자가 잘 걸러내면 과잉 의존은 낮을 수 있으므로 A1·A2 와 따로 본다.

입력
  data/behavior-indicators.ttl  지표 정의(열, 시점 tc:phase). pyoxigraph 로 조회
  data/behavior-events.csv      에피소드별 행동 기록과 라벨(ai_fail, over_reliance)
방법 (분석마다 같은 세 관점)
  1) 단변량: 두 집단의 발생률, Fisher 정확 검정, Benjamini-Hochberg 보정
  2) 단일 지표 AUC: 지표 하나로 가를 때 5겹 교차검증 AUC
  3) 다변량: 표준화 로지스틱 회귀 계수, 검증 셋 permutation importance(5겹 평균) ← 순위 기준
출력
  화면 표 + data/indicator-assessment.ttl (분석 실행 3개와 지표별 평가를 PROV 와 함께)
주의: '유의'는 연관이지 원인이 아니다. 순위는 해석 판단의 후보이고, 채택은 사람이 한다.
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

ANALYSES = [
    # (id, 제목, 라벨 열, 대상 집단 조건, 입력 시점)
    ("ai_fail_all", "A1  AI 실패 · 모든 지표 (오프라인)", "ai_fail", None,
     {"pre_decision", "at_decision", "post_decision"}),
    ("ai_fail_realtime", "A2  AI 실패 · 결정 전 지표만 (실시간 후보)", "ai_fail", None, {"pre_decision"}),
    ("over_reliance", "B   과잉 의존 · AI가 틀린 에피소드 중 · 결정 전 지표만", "over_reliance",
     ("ai_fail", 1), {"pre_decision"}),
]


def indicators():
    s = ox.Store()
    s.load(path=str(BASE / "data/behavior-indicators.ttl"), format=ox.RdfFormat.TURTLE)
    q = f"""PREFIX tc: <{TC}> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?i ?col ?label ?phase WHERE {{
      ?i a tc:BehaviorIndicator ; tc:column ?col ; rdfs:label ?label ; tc:phase ?phase }} ORDER BY ?col"""
    return [(r["i"].value.replace(TC, ""), r["col"].value, r["label"].value, r["phase"].value)
            for r in s.query(q)]


def analyze(rows, inds, label, pop, phases):
    if pop:
        rows = [r for r in rows if int(r[pop[0]]) == pop[1]]
    inds = [i for i in inds if i[3] in phases]
    X = np.array([[int(r[i[1]]) for i in inds] for r in rows], dtype=float)
    y = np.array([int(r[label]) for r in rows])
    res = []
    pvals = []
    for j in range(len(inds)):
        x = X[:, j]
        a, b = int(((x == 1) & (y == 1)).sum()), int(((x == 0) & (y == 1)).sum())
        c, d = int(((x == 1) & (y == 0)).sum()), int(((x == 0) & (y == 0)).sum())
        o, p = fisher_exact([[a, b], [c, d]])
        res.append({"ind": inds[j], "pos": a / (a + b), "neg": c / (c + d), "or": o})
        pvals.append(p)
    for r, p in zip(res, false_discovery_control(pvals, method="bh")):
        r["p"] = p
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    for j, r in enumerate(res):
        r["auc"] = cross_val_score(LogisticRegression(), X[:, [j]], y, cv=cv, scoring="roc_auc").mean()
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    full = cross_val_score(model, X, y, cv=cv, scoring="roc_auc").mean()
    pi, coef = np.zeros(len(inds)), np.zeros(len(inds))
    for tr, te in cv.split(X, y):
        model.fit(X[tr], y[tr])
        coef += model[-1].coef_[0] / cv.n_splits
        pi += permutation_importance(model, X[te], y[te], scoring="roc_auc", n_repeats=30,
                                     random_state=SEED).importances_mean / cv.n_splits
    for j, r in enumerate(res):
        r["coef"], r["pi"] = coef[j], pi[j]
    res.sort(key=lambda r: -r["pi"])
    return res, full, len(y), int(y.sum())


def main():
    inds = indicators()
    rows = list(csv.DictReader((BASE / "data/behavior-events.csv").open(encoding="utf-8")))
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    ttl = ["@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .",
           "@prefix prov: <http://www.w3.org/ns/prov#> .",
           f"@prefix tc:   <{TC}> .", "",
           "# 생성 파일: scripts/rank_indicators.py. 직접 고치지 않는다. 가상 데이터 분석 결과.", ""]
    for aid, title, label, pop, phases in ANALYSES:
        res, full, n, npos = analyze(rows, inds, label, pop, phases)
        print(f"\n[{title}]  에피소드 {n}건, 양성 {npos}건, 전체 모델 교차검증 AUC = {full:.3f}")
        print(f"  {'순위':>2}  {'지표':20} {'시점':13} {'양성시':>6} {'음성시':>6} {'OR':>6} {'p(BH)':>8} {'단일AUC':>7} {'계수':>6} {'PI':>6}")
        for k, r in enumerate(res, 1):
            flag = "*" if r["p"] < 0.05 else " "
            print(f"  {k:>3}{flag} {r['ind'][2]:20} {r['ind'][3]:13} {r['pos']:6.1%} {r['neg']:6.1%} "
                  f"{r['or']:6.2f} {r['p']:8.1e} {r['auc']:7.3f} {r['coef']:+6.2f} {r['pi']:6.3f}")
        target = "tc:AIFailure" if label == "ai_fail" else "tc:OverReliance"
        ttl += [f"tc:analysis_{aid} a tc:IndicatorAnalysis ;",
                f'    tc:target "{label}" ; tc:signalOf {target} ;',
                f'    tc:population "{"전체 에피소드" if not pop else "AI가 틀린 에피소드 (A=0)"}" ;',
                f'    tc:featurePhases "{" ".join(sorted(phases))}" ;',
                f'    prov:endedAtTime "{now}"^^xsd:dateTime ;',
                f"    tc:modelAuc {full:.4f} .", ""]
        for k, r in enumerate(res, 1):
            ttl += [f"tc:assessment_{aid}_{r['ind'][1]} a tc:IndicatorAssessment ;",
                    f"    tc:assesses tc:{r['ind'][0]} ; prov:wasGeneratedBy tc:analysis_{aid} ;",
                    f"    tc:rank {k} ; tc:ratePositive {r['pos']:.4f} ; tc:rateNegative {r['neg']:.4f} ;",
                    f'    tc:pValueAdjusted "{r["p"]:.6g}"^^xsd:double ;',
                    f"    tc:singleAuc {r['auc']:.4f} ; tc:permutationImportance {r['pi']:.4f} .", ""]
    print("\n  * BH 보정 p < 0.05. OR>1 이면 양성(실패·과잉 의존) 쪽에서 더 자주 나타남")
    (BASE / "data/indicator-assessment.ttl").write_text("\n".join(ttl), encoding="utf-8")
    print("→ data/indicator-assessment.ttl")


if __name__ == "__main__":
    main()
