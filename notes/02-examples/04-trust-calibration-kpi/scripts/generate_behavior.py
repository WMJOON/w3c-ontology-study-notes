"""
에피소드별 행동 기록(가상)을 만든다 → data/behavior-events.csv
에피소드의 A(AI 정오)는 episodes.ttl 에서 읽고, 행동은 A 에 따라 다른 확률로 뽑는다.
실제로는 분석 도구의 원시 이벤트를 웨어하우스에서 에피소드 단위로 집계해 이 표를 만든다.
생성 규칙(정답)을 알고 있어서 분석 스크립트가 제대로 찾는지 확인할 수 있다.
"""
import csv
import random
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
random.seed(20261219)

# (A=0 일 때 확률, A=1 일 때 확률). 가상 설정.
RULES = {
    "source_then_edit": (0.55, 0.06),   # 강한 신호
    "undo_5min":        (0.25, 0.05),   # 중간
    "regenerate":       (0.20, 0.08),   # 약함
    "source_only":      (0.20, 0.15),   # 거의 무관
    "long_dwell":       (0.35, 0.28),   # 거의 무관
    "quick_accept":     (0.30, 0.45),   # 반대 방향 (AI 가 틀려도 바로 적용하면 과잉 의존 신호)
}

rows = []
for m in re.finditer(r"tc:(ep_\w+) a tc:Episode ; tc:inSet tc:(set_\w+) ;.*?tc:a (\d)",
                     (BASE / "data/episodes.ttl").read_text(encoding="utf-8")):
    ep, st, a = m.group(1), m.group(2), int(m.group(3))
    row = {"episode": ep, "set": st, "ai_fail": 1 - a}
    for col, (p_fail, p_ok) in RULES.items():
        row[col] = int(random.random() < (p_fail if a == 0 else p_ok))
    rows.append(row)

out = BASE / "data/behavior-events.csv"
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(f"{len(rows)}건, AI 실패 {sum(r['ai_fail'] for r in rows)}건 → {out.relative_to(BASE)}")
