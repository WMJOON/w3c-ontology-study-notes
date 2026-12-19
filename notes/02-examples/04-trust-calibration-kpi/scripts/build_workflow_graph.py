"""
실행 로그(JSONL) → 그래프에 남길 것만 TTL 로 만든다.

  data/workflow-kpis.ttl    관측 묶음(버전별, 버전×업무별)과 KPI 결과(tc:MetricResult). 로그 SHA-256 기록
  data/workflow-traces.ttl  실행 그래프 표본 (실행·턴·단계 실행·산출물·평가·실패·복구·개입)

원시 이벤트 전체를 RDF 로 옮기지 않는다. 집계와, 질의로 따라가 볼 만한 표본 실행만 옮긴다.
"""
import json
from pathlib import Path

from workflow_lib import BASE, kpis, load, log_sha256, set_counts, slices

PFX = """@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix wm:   <https://mso.dev/ontology/work-memory#> .
@prefix tc:   <https://example.org/trust-calibration#> .
@prefix wf:   <https://example.org/workflow-optimization#> .
"""


def lit(x):
    return json.dumps(x, ensure_ascii=False)


def build_kpis(runs, sha):
    L = [PFX, "# 생성 파일: scripts/build_workflow_graph.py. 직접 고치지 않는다. 가상 데이터.", ""]
    for name, rs in slices(runs).items():
        c = set_counts(rs)
        scope = name.replace("_", " task=", 1) if "_" in name else name
        L += [f"tc:wset_{name} a tc:ObservationSet ; rdfs:label {lit('실행 묶음 ' + name)}@ko ;",
              f"    wf:scope {lit('version=' + scope)} ; wf:fromLog {lit('data/runs/execution-log.jsonl sha256:' + sha)} ;",
              f"    wf:runCount {c['runCount']} ; wf:evaluatedCount {c['evaluatedCount']} ;"
              f" wf:independentEvaluations {c['independentEvaluations']} .", ""]
        for k, v in kpis(rs).items():
            rid = f"tc:kpi_{k}_{name}"
            head = f"{rid} a tc:MetricResult ; tc:definition tc:{k}_v1_0 ; tc:fromSet tc:wset_{name} ;"
            if len(v) == 1:
                L += [head, f"    tc:undefinedReason {lit(v[0])} .", ""]
            elif v[1] == 0:
                L += [head, f"    tc:undefinedReason \"분모가 0이면 미정의, 0%로 대체하지 않음\" .", ""]
            else:
                n, d = v
                val = round(n / d, 4)
                nlit = f"\"{n}\"^^xsd:decimal" if isinstance(n, float) else str(n)
                L += [head, f"    tc:numerator {nlit} ; tc:denominator {d} ; tc:value {val} .", ""]
    (BASE / "data/workflow-kpis.ttl").write_text("\n".join(L), encoding="utf-8")


def pick_sample(runs):
    """질의 예시용 표본: 유형별로 앞에서 몇 건씩 (결정적)"""
    want = [
        ("v1 맥락 누락 실패", lambda r: r["workflow_version"] == "v1" and r["first_error_step"] == "gather", 3),
        ("v1 조용한 실패", lambda r: r["workflow_version"] == "v1" and r["eval_status"] == "failure"
         and r["detected_step"] is None and r["first_error_step"] == "extract", 2),
        ("v1 경보 뒤에도 남은 실패", lambda r: r["workflow_version"] == "v1" and r["eval_status"] == "failure"
         and r["detected_step"] == "verify", 2),
        ("v1 사람 검토", lambda r: r["workflow_version"] == "v1" and r["human_intervention"], 2),
        ("v1 전체 재실행 복구", lambda r: r["workflow_version"] == "v1" and r["recovery"]
         and r["recovery"][0]["restart_from"] == "gather" and r["eval_status"] == "success", 2),
        ("v2 위치 재실행 복구", lambda r: r["workflow_version"] == "v2" and r["recovery"]
         and r["recovery"][0]["restart_from"] in ("extract", "draft"), 3),
        ("v2 되묻기", lambda r: r["workflow_version"] == "v2" and r["intervention_type"] == "system_clarification", 2),
        ("v2 미평가", lambda r: r["workflow_version"] == "v2" and r["eval_status"] == "unevaluated", 2),
        ("정상 성공", lambda r: r["eval_status"] == "success" and not r["recovery"], 2),
    ]
    out, seen = [], set()
    for label, f, n in want:
        got = [r for r in runs if f(r) and r["run_id"] not in seen][:n]
        for r in got:
            seen.add(r["run_id"])
            out.append((label, r))
    return out


def x(s):
    return "wf:x_" + s.replace("-", "_")


def build_traces(runs):
    L = [PFX, "# 생성 파일: scripts/build_workflow_graph.py. 실행 그래프 표본 (가상 데이터).", ""]
    for label, r in pick_sample(runs):
        rid = "wf:" + r["run_id"].replace("-", "_")
        L += [f"# ── {r['run_id']}: {label}",
              f"{rid} a wf:WorkflowRun ; rdfs:label {lit(label)}@ko ;",
              f"    wf:followsVersion wf:wfv_{r['workflow_version']} ; wf:taskType wf:task_{r['task_type']} ;",
              f"    wf:context wf:ctx_{r['context']} ;",
              f"    prov:startedAtTime \"{r['started_at']}\"^^xsd:dateTime ; prov:endedAtTime \"{r['completed_at']}\"^^xsd:dateTime ."]
        turns = sorted({s["turn_id"] for s in r["_steps"]} | {f"{r['run_id']}-T{i}" for i in range(1, r["turn_count"] + 1)})
        for t in turns:
            L.append(f"{x(t)} a wf:Turn ; wf:partOfRun {rid} .")
        prev = None
        last_of = {}
        for s in r["_steps"]:
            e = x(s["step_exec_id"])
            res = "wf:res_" + s["resource_id"].split("+")[-1]
            L.append(f"{e} a wf:ExecutionStep ; wf:partOfRun {rid} ; wf:inTurn {x(s['turn_id'])} ;")
            L.append(f"    wf:executesStep wf:step_{s['step_id']} ; wf:resource {res} ;")
            if "+" in s["resource_id"]:
                L.append("    wf:resource wf:res_rule_engine ;")
            L.append(f"    prov:startedAtTime \"{s['started_at']}\"^^xsd:dateTime ;")
            for u in s["used"]:
                L.append(f"    prov:used wf:art_{u.replace('-', '_')} ;")
            if s["retry_of"]:
                L.append(f"    wf:retryOf {x(s['retry_of'])} ;")
            L[-1] = L[-1].rstrip(" ;") + " ."
            L.append(f"wf:art_{s['step_exec_id'].replace('-', '_')} a wf:Artifact ; prov:wasGeneratedBy {e} .")
            if prev:
                L.append(f"{prev} wf:precedes {e} .")
            prev = e
            last_of[s["step_id"]] = e
        ind = r["evaluation_ref"] == "eval:independent"
        st = {"success": "wf:Success", "failure": "wf:Failure", "unevaluated": "wf:Unevaluated"}[r["eval_status"]]
        L.append(f"wf:eval_{r['run_id'].replace('-', '_')} a wf:Evaluation ; wf:evaluates {rid} ; wf:evalStatus {st} ;"
                 f" wf:independent {'true' if ind else 'false'} ; wf:criterion \"산출물이 업무 성공 기준을 만족하는가\" .")
        fe = None
        if r["eval_status"] == "failure" or r["alarm_count"]:
            fe = f"wf:fail_{r['run_id'].replace('-', '_')}"
            ftype = r["failure_type"] or "alarm_resolved"
            L.append(f"{fe} a wf:FailureEvent ; wf:failureType {lit(ftype)} ; wm:severity \"medium\" ;")
            if r["first_error_step"]:
                L.append(f"    wf:firstErrorAt {last_of[r['first_error_step']]} ; wm:occurredAtStep wf:step_{r['first_error_step']} ;")
            alarms = [s for s in r["_steps"] if s["step_id"] == "verify"]
            if r["alarm_count"]:
                L.append(f"    wf:detectedAt {x(alarms[0]['step_exec_id'])} ;")
            L[-1] = L[-1].rstrip(" ;") + " ."
        for i, rec in enumerate(r["recovery"], 1):
            rr = f"wf:rec_{r['run_id'].replace('-', '_')}_{i}"
            frm = "draft" if rec["restart_from"] == "human" else rec["restart_from"]
            L.append(f"{rr} a wf:RecoveryAction ; wf:partOfRun {rid} ; wf:restartsFrom wf:step_{frm} ;"
                     f" wf:recovered {'true' if rec['recovered'] else 'false'}"
                     + (f" ; wf:recovers {fe} ." if fe else " ."))
        if r["intervention_type"] != "none":
            L.append(f"wf:int_{r['run_id'].replace('-', '_')} a tc:Intervention ; wf:partOfRun {rid} ;"
                     f" rdfs:label {lit(r['intervention_type'])} .")
        L.append("")
    (BASE / "data/workflow-traces.ttl").write_text("\n".join(L), encoding="utf-8")


def main():
    runs = load()
    sha = log_sha256()
    build_kpis(runs, sha)
    build_traces(runs)
    print(f"→ data/workflow-kpis.ttl, data/workflow-traces.ttl (표본 {len(pick_sample(runs))}건), 로그 sha256:{sha[:12]}…")


if __name__ == "__main__":
    main()
