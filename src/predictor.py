import numpy as np
import pandas as pd


def parse_record_win_rate(record_str: str) -> float:
    """'6승0무4패' 또는 '32-0-41' 같은 문자열에서 승률을 계산합니다."""
    if pd.isna(record_str):
        return 0.5
    s = str(record_str)
    try:
        if "승" in s and "패" in s:
            w = int(s.split("승")[0])
            rest = s.split("승")[1]
            if "무" in rest:
                l = int(rest.split("무")[1].replace("패", ""))
            else:
                l = int(rest.replace("패", ""))
        elif "-" in s:
            parts = s.split("-")
            w, l = int(parts[0]), int(parts[2])
        else:
            return 0.5
        return w / (w + l) if (w + l) > 0 else 0.5
    except Exception:
        return 0.5


def log5_win_probability(p_a: float, p_b: float) -> float:
    """
    빌 제임스의 Log5 공식으로 두 팀(A vs B)의 맞대결 승리 확률을 계산합니다.
    P(A beats B) = (pA - pA*pB) / (pA + pB - 2*pA*pB)
    """
    denom = p_a + p_b - 2 * p_a * p_b
    if denom == 0:
        return 0.5
    return (p_a - p_a * p_b) / denom


def predict_match(team_a_row: pd.Series, team_b_row: pd.Series, n_sim: int = 10000):
    """
    시즌 승률(70%) + 최근 10경기 승률(30%)로 팀 전력을 보정한 뒤
    Log5 공식으로 승리 확률을 구하고 몬테카를로 시뮬레이션을 수행합니다.
    """
    win_a = float(team_a_row["승률"])
    win_b = float(team_b_row["승률"])

    recent_a = parse_record_win_rate(team_a_row.get("최근10경기", None))
    recent_b = parse_record_win_rate(team_b_row.get("최근10경기", None))

    # 가중 보정 승률 (시즌 70% + 최근 흐름 30%)
    adj_a = np.clip(win_a * 0.7 + recent_a * 0.3, 0.05, 0.95)
    adj_b = np.clip(win_b * 0.7 + recent_b * 0.3, 0.05, 0.95)

    prob_a = log5_win_probability(adj_a, adj_b)
    prob_b = 1.0 - prob_a

    # 몬테카를로 시뮬레이션 (n_sim번 가상 경기)
    rng = np.random.default_rng(42)
    wins_a = int(rng.binomial(1, prob_a, size=n_sim).sum())
    wins_b = n_sim - wins_a

    return {
        "adj_a": adj_a,
        "adj_b": adj_b,
        "prob_a": prob_a,
        "prob_b": prob_b,
        "wins_a": wins_a,
        "wins_b": wins_b,
        "recent_a": recent_a,
        "recent_b": recent_b,
    }