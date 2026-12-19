"""
워크플로 실행 로그 분석 (docs/02·03·04·05 의 숫자를 만드는 스크립트)

  [1] 기술통계: 차원별 성공·실패율 (분모 = 평가 완료 실행), 평가 커버리지
  [2] 조건부 실패 확률: Beta-Binomial 사후 분포와 95% 신용구간
  [3] 상호작용: 로지스틱 회귀 (실행 시작 시점에 알 수 있는 인자만)
  [4] 실행 그래프: 상태 전이, 재작업 루프, 최초 오류 위치 vs 발견 위치, 병목, 복구 경로
  [5] 인간 개입: 경보가 난 실행에서 개입 방식별 결과와 비용
  [6] 개선 전후 비교: 같은 업무 유형 안에서, 맥락 구성을 맞춘 비교

필요 패키지: numpy, scipy, scikit-learn. 모든 수치는 가상 데이터.
연관은 인과가 아니다. 개선 효과의 근거는 [6]의 같은 조건 비교와, 그 뒤의 통제 실험이다.
"""
import sys
from collections import Counter, defaultdict

import numpy as np
from scipy.stats import beta
from sklearn.linear_model import LogisticRegression

from workflow_lib import (DECISION_TIME_FIELDS, ORIGIN_STEPS, POST_HOC_FIELDS, STEPS, TASKS,
                          evaluated, load)

PRIOR = (1, 1)      # Beta(1,1): 정보 없는 사전 분포
MIN_N = 20          # 이보다 적으면 '표본 부족' 표시


def post(fail, n):
    a, b = PRIOR[0] + fail, PRIOR[1] + n - fail
    return a / (a + b), beta.ppf(0.025, a, b), beta.ppf(0.975, a, b)


def h(title):
    print(f"\n{'=' * 78}\n{title}\n{'=' * 78}")


def section_descriptive(runs):
    h("[1] 기술통계: 실패율 = 실패 / 평가 완료 실행. 미평가는 따로 센다")
    dims = {
        "업무 유형": lambda r: r["task_type"],
        "워크플로 버전": lambda r: r["workflow_version"],
        "맥락": lambda r: r["context"],
        "추출 자원": lambda r: r["extract_resource"],
        "model_A 버전 (초안)": lambda r: r["model_A_version"],
        "인간 개입": lambda r: "있음" if r["human_intervention"] else "없음",
        "실행 경로": lambda r: "재작업 있음" if r["retry_count"] else "한 번에 통과",
    }
    for name, key in dims.items():
        c = defaultdict(Counter)
        for r in runs:
            c[key(r)][r["eval_status"]] += 1
        print(f"\n  {name}")
        print(f"    {'값':22} {'실행':>5} {'평가':>5} {'실패':>5} {'실패율':>8} {'평가 커버리지':>12}")
        for k in sorted(c):
            s, f, u = c[k]["success"], c[k]["failure"], c[k]["unevaluated"]
            ev = s + f
            fr = f"{f / ev:.1%}" if ev else "미정의"
            print(f"    {k:22} {s + f + u:5} {ev:5} {f:5} {fr:>8} {ev / (s + f + u):>12.1%}")
    print("\n  ※ '실행 경로'와 '인간 개입'은 실행이 끝난 뒤에야 알 수 있다. 원인이 아니라 결과일 수 있다.")
    # 단계별: 최초 오류 위치
    ev = evaluated(runs)
    print("\n  같은 버전(v1) 안에서 model_A 버전별 code_fix 실패율 (워크플로 버전과 섞이지 않게)")
    for mv in ("2026-10", "2026-11"):
        rs = [r for r in evaluated(runs) if r["workflow_version"] == "v1" and r["task_type"] == "code_fix"
              and r["model_A_version"] == mv]
        f = sum(r["eval_status"] == "failure" for r in rs)
        fd = sum(r["first_error_step"] == "draft" for r in rs)
        print(f"    model_A {mv}: 실패 {f}/{len(rs)} ({f / len(rs):.1%}), 그중 draft 원천 {fd}건")
    print("    ※ 버전 전체로 묶으면 model_A 2026-11 은 v2 개선과 겹쳐 오히려 좋아 보인다 (교란).")
    print("\n  단계별 최초 오류 (평가된 실패의 사후 분석)")
    for v in ("v1", "v2"):
        e = [r for r in ev if r["workflow_version"] == v]
        c = Counter(r["first_error_step"] for r in e if r["eval_status"] == "failure")
        print(f"    {v}: " + ", ".join(f"{s} {c[s]}건({c[s] / len(e):.1%})" for s in ORIGIN_STEPS) + f"  / 평가 {len(e)}건")


def section_conditional(runs):
    h("[2] 조건부 실패 확률 P(실패 | 업무, 단계, 자원, 맥락): Beta(1,1) 사후 평균과 95% 신용구간")
    ev = evaluated(runs)
    rows = []
    for step in ORIGIN_STEPS:
        groups = defaultdict(list)
        for r in ev:
            res = {"gather": r["_steps"][0]["resource_id"], "extract": r["extract_resource"],
                   "draft": "model_A@" + r["model_A_version"]}[step]
            groups[(r["task_type"], res, r["context"])].append(r["first_error_step"] == step)
        for (task, res, ctx), xs in groups.items():
            n, f = len(xs), sum(xs)
            m, lo, hi = post(f, n)
            rows.append((m, step, task, res, ctx, f, n, lo, hi))
    rows.sort(reverse=True)
    print(f"  {'단계':8} {'업무':17} {'자원':22} {'맥락':15} {'실패/n':>8} {'관측':>6} {'사후평균':>7} {'95% CrI':>15}")
    for m, step, task, res, ctx, f, n, lo, hi in rows[:12]:
        warn = "  표본 부족" if n < MIN_N else ""
        print(f"  {step:8} {task:17} {res:22} {ctx:15} {f:>3}/{n:<4} {f / n:6.1%} {m:7.1%}  [{lo:5.1%}, {hi:5.1%}]{warn}")
    print("  ※ 관측 비율과 사후 평균이 크게 다르거나 구간이 넓으면 표본이 적다는 뜻이다. 위험도로 확정하지 않는다.")
    return rows


def onehot(runs, interactions=True):
    cols, X = [], []
    levels = {"task": TASKS, "ctx": ["missing_fields", "legacy_format"], "ext": ["model_B"],
              "ver": ["v2"], "mA": ["2026-11"]}

    def feats(r):
        f = {f"task={t}": r["task_type"] == t for t in TASKS[1:]}
        f.update({f"ctx={c}": r["context"] == c for c in levels["ctx"]})
        f["extract=model_B"] = r["extract_resource"] == "model_B"
        f["version=v2"] = r["workflow_version"] == "v2"
        f["model_A=2026-11"] = r["model_A_version"] == "2026-11"
        if interactions:
            for t in TASKS[1:]:
                f[f"ctx=missing×task={t}"] = r["context"] == "missing_fields" and r["task_type"] == t
                f[f"model_A=2026-11×task={t}"] = r["model_A_version"] == "2026-11" and r["task_type"] == t
            f["ctx=missing×v2"] = r["context"] == "missing_fields" and r["workflow_version"] == "v2"
        return f
    for r in runs:
        f = feats(r)
        cols = list(f)
        X.append([float(v) for v in f.values()])
    return cols, np.array(X)


def section_interaction(runs):
    h("[3] 상호작용: 로지스틱 회귀 (실패=1). 입력은 실행 시작 시점에 알 수 있는 인자만")
    print("  입력 후보: " + ", ".join(DECISION_TIME_FIELDS))
    print("  제외(실행 뒤에만 생김, 넣으면 누수): " + ", ".join(POST_HOC_FIELDS))
    ev = evaluated(runs)
    cols, X = onehot(ev)
    y = np.array([r["eval_status"] == "failure" for r in ev], dtype=int)
    m = LogisticRegression(C=10.0, max_iter=2000).fit(X, y)
    order = np.argsort(-np.abs(m.coef_[0]))
    print(f"  평가 완료 {len(ev)}건, 실패 {y.sum()}건. 계수(로그 오즈) 큰 순:")
    for j in order[:10]:
        print(f"    {cols[j]:32} {m.coef_[0][j]:+6.2f}  (해당 {int(X[:, j].sum())}건)")
    print("  ※ 표본이 적은 상호작용 항은 계수가 커 보여도 불안정하다. 관측 연관이지 인과 효과가 아니다.")
    return cols, m


def section_graph(runs):
    h("[4] 실행 그래프: 상태 전이 · 재작업 루프 · 오류 위치 vs 발견 위치 · 병목 · 복구 경로")
    trans = Counter()
    for r in runs:
        seq = [s["step_id"] for s in r["_steps"]]
        for a, b in zip(seq, seq[1:]):
            trans[(a, b)] += 1
    print("  상태 전이 (앞 단계 → 다음 단계, 횟수). 뒤로 가는 전이가 재작업 루프다")
    for (a, b), n in sorted(trans.items(), key=lambda kv: -kv[1]):
        back = "  ← 재작업" if STEPS.index(b) <= STEPS.index(a) else ""
        print(f"    {a:8} → {b:8} {n:5}{back}")
    print("  ※ 실행 그래프에는 순환이 있다. DAG 로 가정해 위상 정렬하지 않는다.")

    print("\n  최초 오류 위치 vs 발견 위치 (평가된 실패)")
    m = Counter()
    for r in evaluated(runs):
        if r["eval_status"] == "failure":
            m[(r["workflow_version"], r["first_error_step"], r["detected_step"] or "발견 안 됨(조용한 실패)")] += 1
    for (v, o, d), n in sorted(m.items()):
        print(f"    {v}  최초 오류 {o:8} → 발견 {d:22} {n:4}건")

    print("\n  병목: 단계별 실행 횟수·평균 소요·총 비용 (재시도 포함)")
    agg = defaultdict(lambda: [0, 0.0, 0.0])
    for r in runs:
        for s in r["_steps"]:
            k = (r["workflow_version"], s["step_id"])
            agg[k][0] += 1
            agg[k][1] += s["duration"]
            agg[k][2] += s["execution_cost"]
    for (v, st), (n, d, c) in sorted(agg.items(), key=lambda kv: (kv[0][0], STEPS.index(kv[0][1]))):
        print(f"    {v} {st:8} {n:5}회  평균 {d / n:7.1f}초  비용 {c:8.2f}")

    print("\n  복구 경로: 재실행 시작 위치별 결과 (평가 완료 실행)")
    rc = defaultdict(Counter)
    for r in evaluated(runs):
        if r["recovery"]:
            rc[(r["workflow_version"], r["recovery"][0]["restart_from"])][r["eval_status"]] += 1
    for (v, frm), c in sorted(rc.items()):
        n = c["success"] + c["failure"]
        print(f"    {v} 시작={frm:8} 성공 {c['success']:3}/{n:<3} ({c['success'] / n:.0%})")


def section_human(runs):
    h("[5] 인간 개입: 경보가 난 실행에서 개입 방식별 최종 결과와 비용")
    groups = defaultdict(list)
    for r in evaluated(runs):
        if r["alarm_count"]:
            groups[(r["workflow_version"], "사람 검토" if r["human_intervention"] else "시스템 재실행만")].append(r)
    for (v, how), rs in sorted(groups.items()):
        s = sum(r["eval_status"] == "success" for r in rs)
        m, lo, hi = post(len(rs) - s, len(rs))
        cost = np.mean([r["execution_cost"] for r in rs])
        print(f"    {v} {how:12} 성공 {s:3}/{len(rs):<3} ({s / len(rs):5.1%})  실패율 사후 {m:5.1%} [{lo:4.1%}, {hi:4.1%}]"
              f"  실행당 비용 {cost:5.2f}")
    print("\n  맥락 위험도별 인간 개입률과 실패율")
    for ctx in ("complete", "legacy_format", "missing_fields"):
        rs = [r for r in evaluated(runs) if r["context"] == ctx]
        hi_ = [r for r in rs if r["human_intervention"]]
        lo_ = [r for r in rs if not r["human_intervention"]]
        fr = lambda xs: (sum(r["eval_status"] == "failure" for r in xs) / len(xs)) if xs else float("nan")
        print(f"    {ctx:15} 개입률 {len(hi_) / len(rs):5.1%}  실패율(개입) {fr(hi_):5.1%}  실패율(무개입) {fr(lo_):5.1%}")
    print("  ※ 사람은 경보가 난 어려운 건에 들어가므로 '개입한 실행의 실패율'이 높게 보일 수 있다 (선택 편향).")
    print("    개입 효과는 경보가 난 실행끼리 비교하고, 확정은 통제 실험으로 한다.")


def section_before_after(runs):
    h("[6] 개선 전후 비교: 같은 업무 유형 안에서, 맥락 구성을 v1 기준으로 맞춘 성공률")
    ev = evaluated(runs)
    rng = np.random.default_rng(7)
    results = {}
    for task in TASKS:
        base = [r for r in ev if r["task_type"] == task and r["workflow_version"] == "v1"]
        w = Counter(r["context"] for r in base)
        tot = sum(w.values())
        draws, raw = {}, {}
        for v in ("v1", "v2"):
            rs = [r for r in ev if r["task_type"] == task and r["workflow_version"] == v]
            raw[v] = (sum(r["eval_status"] == "success" for r in rs), len(rs))
            acc = np.zeros(20000)
            for ctx, cnt in w.items():
                xs = [r for r in rs if r["context"] == ctx]
                s = sum(r["eval_status"] == "success" for r in xs)
                acc += cnt / tot * rng.beta(1 + s, 1 + len(xs) - s, 20000)
            draws[v] = acc
        diff = draws["v2"] - draws["v1"]
        p_better = (diff > 0).mean()
        lo, hi = np.percentile(diff, [2.5, 97.5])
        results[task] = (p_better, diff.mean())
        print(f"  {task:17} v1 {raw['v1'][0]}/{raw['v1'][1]} ({raw['v1'][0] / raw['v1'][1]:.1%}) → "
              f"v2 {raw['v2'][0]}/{raw['v2'][1]} ({raw['v2'][0] / raw['v2'][1]:.1%})  "
              f"맥락 보정 차이 {diff.mean():+.1%} [{lo:+.1%}, {hi:+.1%}]  P(v2 > v1) = {p_better:.2f}")
    print("  ※ 시기가 다르므로(v1 10~11월, v2 11~12월) 모델 버전 변화 같은 다른 요인이 섞여 있다.")
    print("    관측 비교는 효과의 후보를 고르는 데 쓰고, 확정은 같은 기간에 두 버전을 나눠 돌리는 실험으로 한다.")
    return results


def main():
    runs = load()
    print(f"실행 {len(runs)}건 (평가 완료 {len(evaluated(runs))}건). 모든 수치는 가상 데이터.")
    sections = sys.argv[1:] or ["1", "2", "3", "4", "5", "6"]
    fns = {"1": section_descriptive, "2": section_conditional, "3": section_interaction,
           "4": section_graph, "5": section_human, "6": section_before_after}
    for k in sections:
        fns[k](runs)


if __name__ == "__main__":
    main()
