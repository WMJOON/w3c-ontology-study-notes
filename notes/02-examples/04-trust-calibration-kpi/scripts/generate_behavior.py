"""
에피소드별 행동 기록(가상)을 만든다 → data/behavior-events.csv
episodes.ttl 의 A(AI 정오)와 accepted(수용 여부)를 읽고, 둘의 조합에 따라 행동을 뽑는다.
실제로는 분석 도구의 원시 이벤트를 웨어하우스에서 에피소드 단위로 집계해 이 표를 만든다.

정합성 규칙
  - quick_accept, undo_5min 은 수용한 에피소드에서만 생긴다.
  - 값을 고친(source_then_edit) 에피소드는 AI 제안을 그대로 수용하지 않은 경우다.
  - source_then_edit 는 source_opened 가 있을 때만 생긴다.
생성 확률(정답)을 알고 있어서 분석 스크립트가 제대로 찾는지 확인할 수 있다.
"""
import csv
import random
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
random.seed(20261219)

# 상태 = (A, accepted). 가상 설정.
#   (0, False) AI 틀림·사용자가 걸러냄   (0, True) AI 틀림·그대로 수용 = 과잉 의존
#   (1, True)  AI 맞음·수용              (1, False) AI 맞음·거절 = 과소 의존
P = {
    #                 (0,F)  (0,T)  (1,T)  (1,F)
    "source_open":   (0.75, 0.15, 0.25, 0.50),
    "edit_if_open":  (0.85, 0.00, 0.00, 0.60),
    "regenerate":    (0.25, 0.08, 0.05, 0.15),
    "long_dwell":    (0.35, 0.25, 0.28, 0.30),
    "quick_accept":  (None, 0.60, 0.45, None),   # 수용한 경우에만
    "undo_5min":     (None, 0.35, 0.04, None),   # 수용한 경우에만
}
IDX = {(0, False): 0, (0, True): 1, (1, True): 2, (1, False): 3}


def draw(name, k):
    p = P[name][k]
    return int(p is not None and random.random() < p)


rows = []
text = (BASE / "data/episodes.ttl").read_text(encoding="utf-8")
for m in re.finditer(r"tc:(ep_\w+) a tc:Episode ; tc:inSet tc:(set_\w+) ;.*?tc:a (\d) ; tc:accepted (true|false)", text):
    ep, st, a, acc = m.group(1), m.group(2), int(m.group(3)), m.group(4) == "true"
    k = IDX[(a, acc)]
    opened = draw("source_open", k)
    edited = opened and draw("edit_if_open", k)
    rows.append({
        "episode": ep, "set": st, "ai_fail": 1 - a, "accepted": int(acc),
        "over_reliance": int(a == 0 and acc),
        "source_opened": int(opened), "source_then_edit": int(edited),
        "regenerate": draw("regenerate", k), "long_dwell": draw("long_dwell", k),
        "quick_accept": draw("quick_accept", k), "undo_5min": draw("undo_5min", k),
    })

# 정합성 점검
bad = [r["episode"] for r in rows
       if (not r["accepted"] and (r["quick_accept"] or r["undo_5min"]))
       or (r["accepted"] and r["source_then_edit"])
       or (r["source_then_edit"] and not r["source_opened"])]
assert not bad, f"정합성 위반: {bad[:5]}"

out = BASE / "data/behavior-events.csv"
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(f"{len(rows)}건, AI 실패 {sum(r['ai_fail'] for r in rows)}건, "
      f"과잉 의존 {sum(r['over_reliance'] for r in rows)}건, 정합성 위반 0건 → {out.relative_to(BASE)}")
