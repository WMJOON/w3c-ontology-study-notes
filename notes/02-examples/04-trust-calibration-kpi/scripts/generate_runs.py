"""
가상 워크플로 실행 로그 생성 (시드 고정, 재현 가능)

출력
  data/runs/execution-log.jsonl   MSO auditlog 와 같은 봉투(id·type·title·text·tags·created_at·author·metadata)
                                  type=execution-step : 단계 실행 한 번
                                  type=workflow-run   : 실행 하나의 요약과 평가
  data/runs/ground-truth.json     생성기가 심은 정답 구조. 분석 코드는 읽지 않고, 테스트만 대조에 쓴다.

이 데이터는 '설정한 실패 구조를 분석 방법이 찾아내는가'를 확인하려는 것이다.
실제 모델의 성능을 보여 주는 자료가 아니다. 모델 이름도 가상이다.

생성 조건 (문서 docs/01-실행이력_온톨로지.md 에 같은 표를 공개한다)
  업무 유형 3: report_summary(보고서 요약) · table_extraction(표 추출) · code_fix(코드 수정)
  단계 5    : gather(맥락 수집) → extract(자료 추출) → draft(초안 생성) → verify(검증) → deliver(전달)
  맥락 3    : complete 70% · missing_fields 20% · legacy_format 10%
  버전 2    : v1 (2026-10-01~11-15) · v2 (2026-11-16~12-15). 업무 유형마다 버전당 120건
  하류 전파 : 앞 단계 산출물에 결함이 있으면 다음 단계 결과도 결함일 확률이 높다 (PROPAGATE)
  평가      : 독립 사후 평가는 실행 종료 7일 뒤에 붙는다. 마지막 주 실행은 아직 미평가가 많다.
"""
import hashlib
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "data/runs"
SEED = 20261219

TASKS = ["report_summary", "table_extraction", "code_fix"]
STEPS = ["gather", "extract", "draft", "verify", "deliver"]
CONTEXTS = [("complete", 0.70), ("missing_fields", 0.20), ("legacy_format", 0.10)]
RUNS_PER_TASK = 120

# 자원과 버전. model_A 는 10월 25일에 버전이 바뀌고 code_fix 초안 품질이 나빠진다(가상 회귀).
RESOURCES = {
    "model_A": {"kind": "model", "cost": 0.020, "sec": 9},
    "model_B": {"kind": "model", "cost": 0.015, "sec": 7},
    "model_C": {"kind": "model", "cost": 0.003, "sec": 3},
    "rule_engine": {"kind": "rule", "cost": 0.0005, "sec": 1},
    "human": {"kind": "human", "cost": 1.50, "sec": 600},
}
MODEL_A_SWITCH = datetime(2026, 10, 25, tzinfo=timezone.utc)

# 단계별 결함 발생 확률 (상류 결함이 없을 때). 키: (자원, 업무 유형)
P_GATHER = {"complete": 0.02, "missing_fields": 0.70, "legacy_format": 0.30}   # model_C, v1
P_GATHER_V2 = {"complete": 0.02, "missing_fields": 0.10, "legacy_format": 0.30}  # 누락 게이트 + 사용자 보충
P_EXTRACT = {("model_A", "report_summary"): 0.05, ("model_A", "table_extraction"): 0.25,
             ("model_A", "code_fix"): 0.08, ("model_B", "table_extraction"): 0.06}
P_DRAFT = {"report_summary": 0.05, "table_extraction": 0.04, "code_fix": 0.10}
P_DRAFT_CODE_AFTER_SWITCH = 0.18
PROPAGATE = 0.85          # 상류 결함이 있으면 이 확률로 결함이 이어진다

# 검증 단계: 결함이 있을 때 찾아낼 확률(재현율)과 결함이 없을 때 잘못 경보할 확률
RECALL = {("model_A", "report_summary"): 0.35, ("model_A", "table_extraction"): 0.40,
          ("model_A", "code_fix"): 0.55,
          ("rule_engine", "table_extraction"): 0.90, ("rule_engine", "code_fix"): 0.85}
FALSE_ALARM = {"model_A": 0.05, "rule_engine": 0.01}

# 복구 정책
#  v1: 경보가 나면 처음(gather)부터 다시 실행. 사람 검토는 경보 건의 30%.
#  v2: 규칙 엔진이 결함 위치를 짚으면 그 단계부터 재실행. 재시도가 실패하면 사람에게 넘김.
HUMAN_FIX = 0.90
MAX_RETRY = 2
EVAL_LAG_DAYS = 7
EVAL_COVERAGE = 0.85      # 평가 기한이 지난 실행 중 독립 평가가 붙는 비율


def plan(version, task):
    """버전·업무 유형에 따른 단계별 자원 배정"""
    extract = "model_B" if (version == "v2" and task == "table_extraction") else "model_A"
    verify = "rule_engine" if (version == "v2" and task != "report_summary") else "model_A"
    gather = "rule_engine+model_C" if version == "v2" else "model_C"
    return {"gather": gather, "extract": extract, "draft": "model_A", "verify": verify,
            "deliver": "rule_engine"}


def model_version(res, t):
    if res == "model_A":
        return "2026-11" if t >= MODEL_A_SWITCH else "2026-10"
    return {"model_B": "2026-09", "model_C": "2026-08", "rule_engine": "1.4", "human": "-"}.get(res, "-")


class Sim:
    def __init__(self):
        self.rng = random.Random(SEED)
        self.records, self.truth = [], {}

    def p(self, x):
        return self.rng.random() < x

    def emit(self, kind, title, meta, t):
        uid = hashlib.sha1(f"{kind}{title}{t.isoformat()}".encode()).hexdigest()[:6]
        self.records.append({
            "id": f"EX-{t.strftime('%Y%m%d-%H%M%S')}-{uid}", "type": kind, "title": title,
            "text": "", "tags": ["execution", kind], "created_at": t.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "author": "workflow-runner", "metadata": meta})

    def step_defect(self, step, res, task, ctx, version, upstream, t):
        """이 단계 산출물에 결함이 생기나. 상류 결함은 PROPAGATE 확률로 이어진다."""
        if upstream and self.p(PROPAGATE):
            return True
        if step == "gather":
            return self.p((P_GATHER_V2 if version == "v2" else P_GATHER)[ctx])
        if step == "extract":
            return self.p(P_EXTRACT[(res, task)])
        if step == "draft":
            if task == "code_fix" and t >= MODEL_A_SWITCH:
                return self.p(P_DRAFT_CODE_AFTER_SWITCH)
            return self.p(P_DRAFT[task])
        return False

    def run(self, run_id, version, task, ctx, start, now):
        assign = plan(version, task)
        st = {"t": start, "turn": 1, "cost": 0.0}
        steps_out, last_exec = [], {}
        art_defect = {s: False for s in STEPS}     # 각 단계 산출물에 결함이 있나 (정답)
        retry, alarms, first_alarm_exec = 0, 0, None
        first_pass = {}                             # 첫 검증 시점의 결함·경보
        recovery, intervention, human_used = [], "none", False

        def exec_step(step, res, retry_of=None, note=""):
            t = st["t"]
            parts = res.split("+")
            dur = sum(RESOURCES[x]["sec"] for x in parts) * (1 + self.rng.random())
            c = sum(RESOURCES[x]["cost"] for x in parts)
            exec_id = f"{run_id}-{len(steps_out) + 1:02d}-{step}"
            prev = STEPS[STEPS.index(step) - 1] if step != "gather" else None
            meta = {"workflow_id": "wf_document_task", "workflow_version": version, "run_id": run_id,
                    "turn_id": f"{run_id}-T{st['turn']}", "step_id": step, "step_exec_id": exec_id,
                    "task_type": task, "context_ref": f"ctx:{ctx}", "resource_id": res,
                    "resource_version": "+".join(model_version(x, t) for x in parts),
                    "started_at": t.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "completed_at": (t + timedelta(seconds=dur)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "retry_count": retry, "retry_of": retry_of, "execution_cost": round(c, 4),
                    "duration": round(dur, 1), "note": note,
                    "used": [last_exec[prev]] if prev in last_exec else []}
            steps_out.append(meta)
            self.emit("execution-step", f"{step} ({res})", meta, t)
            st["t"] = t + timedelta(seconds=dur)
            st["cost"] += c
            retry_src = last_exec.get(step) if retry_of is None and retry > 0 else retry_of
            meta["retry_of"] = retry_src
            last_exec[step] = exec_id
            return meta

        def origin():
            return next((s for s in ("gather", "extract", "draft") if art_defect[s]), None)

        # v2 누락 게이트: missing_fields 는 결정론적으로 드러나므로 사용자에게 되묻는다 (새 턴)
        if version == "v2" and ctx == "missing_fields":
            intervention = "system_clarification"
            st["turn"] += 1

        start_idx = 0
        while True:
            for step in STEPS[start_idx:3]:
                prev = STEPS[STEPS.index(step) - 1] if step != "gather" else None
                upstream = art_defect[prev] if prev else False
                res = assign[step]
                art_defect[step] = self.step_defect(step, res.split("+")[-1], task, ctx, version, upstream, st["t"])
                exec_step(step, res)
            vres = assign["verify"]
            vm = exec_step("verify", vres)
            defect = art_defect["draft"]
            alarm = self.p(RECALL[(vres, task)]) if defect else self.p(FALSE_ALARM[vres])
            if not first_pass:
                first_pass = {"defect": defect, "alarm": alarm}
            if not alarm:
                break
            alarms += 1
            first_alarm_exec = first_alarm_exec or vm["step_exec_id"]
            if retry >= MAX_RETRY:
                break
            retry += 1
            want_human = (version == "v1" and self.p(0.30)) or (version == "v2" and retry == MAX_RETRY)
            if want_human:
                st["turn"] += 1
                human_used, intervention = True, "human_review"
                exec_step("draft", "human", note="human_review")
                fixed = (not defect) or self.p(HUMAN_FIX)
                if defect:
                    recovery.append({"restart_from": "human", "recovered": fixed})
                if fixed:
                    art_defect["draft"] = False
                    break
                continue
            o = origin()
            restart = o if (version == "v2" and vres == "rule_engine" and o) else "gather"
            recovery.append({"restart_from": restart, "recovered": None})
            start_idx = STEPS.index(restart)

        exec_step("deliver", "rule_engine")
        defect = art_defect["draft"]
        final_origin = origin() if defect else None
        for r in recovery:
            if r["recovered"] is None:
                r["recovered"] = not defect
        due = st["t"] + timedelta(days=EVAL_LAG_DAYS) <= now
        known_fail = alarms > 0 and retry >= MAX_RETRY and defect and not human_used
        if known_fail:
            status, basis = "failure", "internal"       # 경보가 끝까지 안 풀린 실패 (내부 평가로 확정)
        elif due and self.p(EVAL_COVERAGE):
            status, basis = ("failure" if defect else "success"), "independent"
        else:
            status, basis = "unevaluated", "none"
        meta = {"workflow_id": "wf_document_task", "workflow_version": version, "run_id": run_id,
                "task_type": task, "context_ref": f"ctx:{ctx}",
                "started_at": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "completed_at": st["t"].strftime("%Y-%m-%dT%H:%M:%SZ"),
                "eval_status": status, "evaluation_ref": f"eval:{basis}",
                # 사후 분석이 짚은 최초 오류 단계와 발견 단계 (평가된 실패에만)
                "first_error_step": final_origin if status == "failure" else None,
                "detected_step": ("verify" if alarms else None) if status == "failure" else None,
                "failure_type": ({"gather": "context_missing", "extract": "extraction_error",
                                  "draft": "generation_error"}.get(final_origin) if status == "failure" else None),
                "intervention_type": intervention, "human_intervention": human_used,
                "alarm_count": alarms, "first_pass_alarm": first_pass["alarm"],
                # 독립 평가는 최종 산출물과 함께 첫 검증 시점의 초안도 판정한다 (탐지 재현율 계산용)
                "first_pass_defect": first_pass["defect"] if basis == "independent" else None,
                "retry_count": retry, "recovery": recovery,
                "turn_count": st["turn"], "execution_cost": round(st["cost"], 4),
                "duration": round((st["t"] - start).total_seconds(), 1)}
        self.emit("workflow-run", f"{run_id} {task} {version} → {status}", meta, st["t"])
        self.truth[run_id] = {"defect_delivered": defect, "origin_step": final_origin,
                              "alarmed": alarms > 0, "status": status}


def main():
    sim = Sim()
    now = datetime(2026, 12, 19, tzinfo=timezone.utc)
    periods = {"v1": (datetime(2026, 10, 1, tzinfo=timezone.utc), 46),
               "v2": (datetime(2026, 11, 16, tzinfo=timezone.utc), 30)}
    jobs = []
    for version, (d0, days) in periods.items():
        for task in TASKS:
            for i in range(RUNS_PER_TASK):
                jobs.append((version, task, d0 + timedelta(days=sim.rng.random() * days)))
    jobs.sort(key=lambda j: j[2])
    for n, (version, task, start) in enumerate(jobs, 1):
        r = sim.rng.random()
        ctx = "complete" if r < 0.70 else "missing_fields" if r < 0.90 else "legacy_format"
        sim.run(f"run-{n:04d}", version, task, ctx, start, now)

    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "execution-log.jsonl").open("w", encoding="utf-8") as f:
        for rec in sim.records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    (OUT / "ground-truth.json").write_text(json.dumps(sim.truth, ensure_ascii=False, indent=1), encoding="utf-8")
    runs = [r for r in sim.records if r["type"] == "workflow-run"]
    steps = [r for r in sim.records if r["type"] == "execution-step"]
    by = {}
    for r in runs:
        by[r["metadata"]["eval_status"]] = by.get(r["metadata"]["eval_status"], 0) + 1
    print(f"실행 {len(runs)}건, 단계 실행 {len(steps)}건, 평가 상태 {by} → data/runs/")


if __name__ == "__main__":
    main()
