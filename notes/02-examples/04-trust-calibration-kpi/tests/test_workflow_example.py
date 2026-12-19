"""04 예제 회귀 테스트. 실행: python -m unittest discover -s tests (예제 폴더에서)

생성기 재현성, SHACL(정상·비정상), KPI 재계산, 분모 규칙, 심어 둔 구조의 복원,
결정 시점 변수 분리, 기존 신뢰 보정 분석(analyze_trust_kpi.py) 출력 불변을 확인한다.
ground-truth.json 은 이 테스트만 읽는다. 분석 스크립트는 읽지 않는다.
"""
import importlib, io, json, subprocess, sys, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))
import workflow_lib as wl            # noqa: E402
import check_workflow_graph as cg    # noqa: E402


def rate(rs, pred):
    return sum(map(pred, rs)) / len(rs)


class Generator(unittest.TestCase):
    def test_same_seed_same_log(self):
        gen = importlib.import_module("generate_runs")
        with tempfile.TemporaryDirectory() as d:
            old = gen.OUT
            gen.OUT = Path(d)
            try:
                with redirect_stdout(io.StringIO()):
                    gen.main()
            finally:
                gen.OUT = old
            self.assertEqual(wl.log_sha256(Path(d) / "execution-log.jsonl"), wl.log_sha256())

    def test_log_consistency(self):
        runs = wl.load()
        truth = json.loads((BASE / "data/runs/ground-truth.json").read_text(encoding="utf-8"))
        self.assertEqual(len(runs), 720)
        for r in runs:
            self.assertGreaterEqual(len(r["_steps"]), 4)
            ids = {s["step_exec_id"] for s in r["_steps"]}
            for s in r["_steps"]:                      # 쓴 산출물은 같은 실행 안에 있어야 한다
                self.assertTrue(set(s["used"]) <= ids, s["step_exec_id"])
            if r["eval_status"] != "unevaluated":       # 평가 결과는 숨은 정답과 맞아야 한다
                self.assertEqual(r["eval_status"], truth[r["run_id"]]["status"])
        self.assertEqual({r["task_type"] for r in runs}, set(wl.TASKS))
        self.assertTrue(any(r["eval_status"] == "unevaluated" for r in runs))


class Shacl(unittest.TestCase):
    def test_good_passes(self):
        ok, msgs = cg.shacl(cg.GOOD)
        self.assertTrue(ok, msgs)

    def test_every_bad_item_caught(self):
        ok, msgs = cg.shacl(cg.GOOD + [cg.BAD])
        self.assertFalse(ok)
        from rdflib import Graph, RDF, URIRef
        g = Graph().parse(cg.BAD)
        helper = URIRef("https://example.org/trust-calibration#ObservationSet")   # 위반 대상이 참조하는 보조 노드
        bad = {cg.short(s) for s, t in g.subject_objects(RDF.type) if t != helper}
        caught = {n for n, _ in msgs}
        self.assertEqual(bad - caught, set())


class Kpi(unittest.TestCase):
    def test_stored_equals_recomputed(self):
        n, bad = cg.recompute_mismatches()
        self.assertGreater(n, 100)
        self.assertEqual(bad, [])
        self.assertIn(wl.log_sha256(), (BASE / "data/workflow-kpis.ttl").read_text(encoding="utf-8"))

    def test_unevaluated_excluded(self):
        runs = wl.load()
        k = wl.kpis(runs)
        self.assertEqual(k["workflow_success_rate"][1], len(wl.evaluated(runs)))
        self.assertLess(k["workflow_success_rate"][1], len(runs))

    def test_silent_failure_needs_independent_eval(self):
        runs = [r for r in wl.load() if r["evaluation_ref"] != "eval:independent"]
        k = wl.kpis(runs)
        self.assertEqual(len(k["silent_failure_rate"]), 1)      # 값이 아니라 사유만 남는다
        self.assertEqual(len(k["rair"]), 1)

    def test_empty_slice_undefined(self):
        k = wl.kpis([])
        self.assertEqual(k["workflow_success_rate"], (0, 0))   # 분모 0 → 저장 시 미정의 처리


class PlantedStructure(unittest.TestCase):
    """생성 조건에 심은 구조를 분석이 되찾는지"""

    @classmethod
    def setUpClass(cls):
        cls.ev = wl.evaluated(wl.load())

    def test_v2_table_extraction_fewer_extract_origin_failures(self):
        # v2 의 표 추출은 model_B·규칙 검증·국소 재시작이 한꺼번에 바뀌었다.
        # 이 테스트는 "합친 효과"만 확인하며 model_B 단독 효과를 증명하지 않는다.
        tbl = [r for r in self.ev if r["task_type"] == "table_extraction"]
        a = [r for r in tbl if r["extract_resource"] == "model_A"]
        b = [r for r in tbl if r["extract_resource"] == "model_B"]
        f = lambda r: r["first_error_step"] == "extract"
        self.assertLess(rate(b, f), rate(a, f))

    def test_rule_verify_recalls_more(self):
        runs = wl.load()
        s = wl.slices(runs)
        v1 = wl.kpis(s["v1_table_extraction"])["failure_detection_recall"]
        v2 = wl.kpis(s["v2_table_extraction"])["failure_detection_recall"]
        self.assertGreater(v2[0] / v2[1], v1[0] / v1[1])

    def test_gather_missing_is_top_origin(self):
        v1 = [r for r in self.ev if r["workflow_version"] == "v1"]
        mf = [r for r in v1 if r["context"] == "missing_fields"]
        cp = [r for r in v1 if r["context"] == "complete"]
        f = lambda r: r["first_error_step"] == "gather"
        self.assertGreater(rate(mf, f), 3 * rate(cp, f))
        origins = [r["first_error_step"] for r in v1 if r["first_error_step"]]
        self.assertEqual(max(set(origins), key=origins.count), "gather")


class GraphQueries(unittest.TestCase):
    def test_q07_covers_every_failure_origin(self):
        s = cg.store()
        _, rows = cg.run_query(s, "07-실패_최초오류_역추적.rq")
        n = len(list(s.query("PREFIX wf: <https://example.org/workflow-optimization#> "
                             "SELECT ?fe WHERE { ?fe a wf:FailureEvent ; wf:firstErrorAt ?o }")))
        self.assertGreater(n, 0)
        self.assertEqual(len(rows), n)


class Leakage(unittest.TestCase):
    def test_decision_time_fields_only(self):
        self.assertFalse(set(wl.DECISION_TIME_FIELDS) & set(wl.POST_HOC_FIELDS))
        src = (BASE / "scripts/analyze_workflow.py").read_text(encoding="utf-8")
        self.assertNotIn("ground-truth", src)
        self.assertIn("DECISION_TIME_FIELDS", src)


class Regression(unittest.TestCase):
    def test_trust_kpi_output_unchanged(self):
        out = subprocess.run([sys.executable, str(BASE / "scripts/analyze_trust_kpi.py")],
                             capture_output=True, text=True, cwd=BASE / "scripts", check=True).stdout
        exp = (Path(__file__).parent / "fixtures/analyze_trust_kpi.expected.txt").read_text(encoding="utf-8")
        self.assertEqual(out, exp)


if __name__ == "__main__":
    unittest.main()
