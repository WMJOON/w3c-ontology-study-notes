"""
가상 에피소드 관측(data/episodes.ttl)을 결정적으로 생성한다.
- 모든 수치는 설명용 가상 데이터다.
- P2 의 RAIR 36/40, RSR 24/30 은 선행 글「신뢰 보정과 신뢰 가능한 위임」의 가상 예시와 같다.
- 각 기간의 수용률(leaf)은 80% 가 되도록 맞췄다.
"""
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

# (h, a, f, accepted, count[, locked]).  h=None 이면 최초 판단 기록 없음
# locked: 최초 판단이 AI 조언 표시 전에 잠겼는가 (기본 True). P3 도구는 조언을 본 뒤에도 H 를 고칠 수 있었다(가상).
PLAN = {
    "set_P1": [  # 최초 판단 없이 수용 여부만 남은 로그: 50건 중 40건 수용
        (None, 1, None, True, 34), (None, 0, None, True, 6),
        (None, 1, None, False, 4), (None, 0, None, False, 6),
    ],
    "set_P2": [  # 140건 중 112건 수용
        (0, 1, 1, True, 36), (0, 1, 0, False, 4),   # RAIR = 36 / 40
        (1, 0, 1, False, 24), (1, 0, 0, True, 6),   # RSR  = 24 / 30
        (1, 1, 1, True, 70),
    ],
    "set_P3": [  # 135건 중 108건 수용
        (0, 1, 1, True, 30), (0, 1, 1, True, 8, False),  # 8건은 조언을 본 뒤 H 를 0 으로 기록
        (0, 1, 0, False, 2),   # RAIR v1.0 = 38 / 40, v1.1(잠금만) = 30 / 32
        (1, 0, 1, False, 25), (1, 0, 0, True, 5),   # RSR  = 25 / 30
        (1, 1, 1, True, 65),
    ],
}


def main() -> None:
    lines = [
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
        "@prefix tc:  <https://example.org/trust-calibration#> .",
        "",
        "# 자동 생성 파일 (scripts/generate_episodes.py). 모든 값은 가상 데이터.",
        "",
    ]
    for set_name, rows in PLAN.items():
        n = 0
        for h, a, f, acc, cnt, *rest in rows:
            locked = rest[0] if rest else True
            for _ in range(cnt):
                n += 1
                ep = f"tc:ep_{set_name[4:]}_{n:03d}"
                props = [f"tc:inSet tc:{set_name}", f"tc:a {a}",
                         f"tc:accepted {'true' if acc else 'false'}"]
                if h is not None:
                    props.insert(1, f"tc:h {h}")
                    props.append(f"tc:hLocked {'true' if locked else 'false'}")
                if f is not None:
                    props.append(f"tc:f {f}")
                lines.append(f"{ep} a tc:Episode ; " + " ; ".join(props) + " .")
        lines.append("")
    (BASE / "data" / "episodes.ttl").write_text("\n".join(lines), encoding="utf-8")
    print("data/episodes.ttl 생성:", {k: sum(r[4] for r in v) for k, v in PLAN.items()})


if __name__ == "__main__":
    main()
