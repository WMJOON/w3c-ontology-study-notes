"""
분석 도구 API 응답(JSON) → leaf 관측(ProxyMetric)과 조회 출처(QueryRun) TTL 적재.

실제 연동에서는 이 자리에서 분석 도구(예: Mixpanel·Amplitude)의 조회 API 를 호출한다.
이 예제는 호출 대신 data/analytics-responses/*.json 의 가상 응답을 읽는다.
그래프에는 원시 이벤트를 옮기지 않고 아래만 남긴다.
  - QueryRun (prov:Activity): 쿼리 ID, 파라미터, 실행 시각, 응답 SHA-256
  - ProxyMetric: 집계값, prov:wasGeneratedBy → QueryRun
  - 사용한 이벤트 정의: prov:used → EventDefinition (plan_version 으로 찾음)
응답의 maps_to 가 기존 ProxyMetric 을 가리키면 값이 같은지 확인하고 출처만 붙인다.
없으면 새 ProxyMetric 을 만들고, 같은 기간의 이전 관측을 prov:wasRevisionOf 로 잇는다.
출력: data/analytics-runs.ttl (생성 파일). 표준 라이브러리만 사용.
"""
import hashlib
import json
from decimal import Decimal
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RESP = BASE / "data/analytics-responses"
OUT = BASE / "data/analytics-runs.ttl"
SETS = {("2026-10-01", "2026-10-31"): "set_P1", ("2026-11-01", "2026-11-30"): "set_P2",
        ("2026-12-01", "2026-12-15"): "set_P3"}
EXISTING = {"metric_obs_01": "0.80", "metric_obs_02": "0.80", "metric_obs_03": "0.80"}  # judgments.ttl 값


def lit(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def main():
    lines = ["@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
             "@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .",
             "@prefix prov: <http://www.w3.org/ns/prov#> .",
             "@prefix tc:   <https://example.org/trust-calibration#> .", "",
             "# 생성 파일: scripts/ingest_analytics.py 가 data/analytics-responses/*.json 에서 만든다. 직접 고치지 않는다.", ""]
    by_set = {}
    for f in sorted(RESP.glob("*.json")):
        raw = f.read_bytes()
        body = json.loads(raw)
        run, p, r = f.stem, body["params"], body["result"]
        st = SETS[(p["from"], p["to"])]
        value = (Decimal(r["numerator"]) / Decimal(r["denominator"])).quantize(Decimal("0.0001"))
        evt = f"evt_accept_{p['plan_version']}"
        lines += [f"tc:{run} a tc:QueryRun ;",
                  f"    tc:querySource tc:src_analytics ; tc:queryId {lit(body['query_id'])} ;",
                  f"    tc:queryParams {lit(json.dumps(p, ensure_ascii=False, sort_keys=True))} ;",
                  f"    prov:used tc:{evt} ;",
                  f"    prov:endedAtTime \"{body['executed_at']}\"^^xsd:dateTime ;",
                  f"    tc:responseHash \"sha256:{hashlib.sha256(raw).hexdigest()}\" .", ""]
        target = body.get("maps_to")
        if target:
            stored = Decimal(EXISTING[target])
            if stored != value.quantize(Decimal("0.01")):
                raise SystemExit(f"{target}: 저장값 {stored} ≠ 응답값 {value}")
            lines += [f"tc:{target} prov:wasGeneratedBy tc:{run} .", ""]
        else:
            target = f"metric_obs_{st[-2:]}_{p['plan_version']}"
            prev = by_set.get(st)
            lines += [f"tc:{target} a tc:ProxyMetric ;",
                      f"    rdfs:label \"수용률 {st[-2:]} = {value:.2%} (이벤트 {p['plan_version']})\"@ko ;",
                      f"    tc:definition tc:acceptance_v1_0 ; tc:inSet tc:{st} ; tc:value {value} ;",
                      f"    prov:wasGeneratedBy tc:{run}" + (f" ;\n    prov:wasRevisionOf tc:{prev} ." if prev else " ."), ""]
        by_set.setdefault(st, target)
        print(f"  {run:10} {p['plan_version']} {st} {r['numerator']}/{r['denominator']}={value:.2%} → tc:{target}")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"→ {OUT.relative_to(BASE)}")


if __name__ == "__main__":
    main()
