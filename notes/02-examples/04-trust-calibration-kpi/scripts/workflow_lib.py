"""
워크플로 실행 로그 공용 함수: 읽기, KPI 계산, 관측 묶음(ObservationSet) 집계.
분석 코드는 ground-truth.json 을 읽지 않는다. 로그에 남은 관측과 평가만 쓴다.
표준 라이브러리만 사용.
"""
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
LOG = BASE / "data/runs/execution-log.jsonl"
TASKS = ["report_summary", "table_extraction", "code_fix"]
STEPS = ["gather", "extract", "draft", "verify", "deliver"]
ORIGIN_STEPS = ["gather", "extract", "draft"]

# 실시간 예측 입력으로 쓸 수 있는 필드 (실행 시작 시점에 알 수 있음)
DECISION_TIME_FIELDS = ["task_type", "context_ref", "workflow_version", "extract_resource", "model_A_version"]
# 실행 뒤에만 생기는 필드. 실시간 예측 입력에 쓰면 누수
POST_HOC_FIELDS = ["alarm_count", "first_pass_alarm", "first_pass_defect", "retry_count", "human_intervention", "recovery", "detected_step",
                   "first_error_step", "eval_status", "duration", "execution_cost"]


def log_sha256(path=LOG):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path=LOG):
    runs, steps = [], defaultdict(list)
    for line in path.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        m = rec["metadata"]
        if rec["type"] == "workflow-run":
            runs.append(m)
        else:
            steps[m["run_id"]].append(m)
    for r in runs:
        ss = steps[r["run_id"]]
        r["_steps"] = ss
        first = {s["step_id"]: s for s in reversed(ss)}
        r["extract_resource"] = first["extract"]["resource_id"]
        r["model_A_version"] = first["draft"]["resource_version"]
        r["context"] = r["context_ref"].split(":")[1]
    return runs


def evaluated(runs):
    return [r for r in runs if r["eval_status"] in ("success", "failure")]


def independent(runs):
    return [r for r in runs if r["evaluation_ref"] == "eval:independent"]


def set_counts(runs):
    """ObservationSet 에 붙일 세 가지 분모 후보"""
    return {"runCount": len(runs), "evaluatedCount": len(evaluated(runs)),
            "independentEvaluations": len(independent(runs))}


def ratio(n, d):
    return None if d == 0 else n / d


def kpis(runs):
    """KPI 12종. 각 값은 (분자, 분모) 또는 (값, None, 사유). 분모 0 이면 미정의."""
    ev, ind = evaluated(runs), independent(runs)
    fails = [r for r in ev if r["eval_status"] == "failure"]
    ind_fail = [r for r in ind if r["eval_status"] == "failure"]
    steps = [s for r in runs for s in r["_steps"]]
    out = {}
    out["workflow_success_rate"] = (sum(r["eval_status"] == "success" for r in ev), len(ev))
    for s in ORIGIN_STEPS:
        out[f"step_success_rate_{s}"] = (sum(r["first_error_step"] != s for r in ev), len(ev))
    if ind:
        out["silent_failure_rate"] = (sum(r["detected_step"] is None for r in ind_fail), len(ind))
        fp = [r for r in ind if r["first_pass_defect"]]
        out["failure_detection_recall"] = (sum(r["first_pass_alarm"] for r in fp), len(fp))
    else:
        out["silent_failure_rate"] = ("독립 사후 평가가 없어 계산 불가",)
        out["failure_detection_recall"] = ("독립 사후 평가가 없어 계산 불가",)
    rec = [r for r in ev if r["recovery"]]
    out["recovery_success_rate"] = (sum(r["eval_status"] == "success" for r in rec), len(rec))
    out["rework_rate"] = (sum(r["retry_count"] > 0 for r in runs), len(runs))
    out["human_intervention_rate"] = (sum(r["human_intervention"] for r in runs), len(runs))
    out["rair"] = ("최초 인간 판단(H) 기록이 없어 계산 불가",)
    out["execution_cost_per_run"] = (round(sum(r["execution_cost"] for r in runs), 4), len(runs))
    traced = [s for s in steps if s["resource_id"] and s["resource_version"]
              and (s["step_id"] == "gather" or s["used"])]
    out["decision_trace_coverage"] = (len(traced), len(steps))
    out["evaluation_coverage"] = (len(ev), len(runs))
    seen, recur = set(), 0
    for r in sorted(fails, key=lambda r: r["started_at"]):
        key = (r["task_type"], r["failure_type"], r["context"])
        recur += key in seen
        seen.add(key)
    out["failure_recurrence_rate"] = (recur, len(fails))
    return out


def slices(runs):
    """KPI 를 잴 관측 묶음: 버전별, 버전×업무 유형별"""
    out = {}
    for v in ("v1", "v2"):
        rv = [r for r in runs if r["workflow_version"] == v]
        out[v] = rv
        for t in TASKS:
            out[f"{v}_{t}"] = [r for r in rv if r["task_type"] == t]
    return out


def fmt_rate(n, d):
    return "미정의(분모 0)" if d == 0 else f"{n}/{d} = {n / d:.1%}"


def counter_table(runs, key):
    """key(run) 별 평가 완료 실행의 성공·실패 수와 미평가 수"""
    c = defaultdict(Counter)
    for r in runs:
        c[key(r)][r["eval_status"]] += 1
    return c
