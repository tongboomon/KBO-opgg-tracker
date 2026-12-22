import pandas as pd
import numpy as np

def calculate_hitter_tiers(df: pd.DataFrame) -> pd.DataFrame:
    """
    타자 기록을 Z-Score로 표준화하고 가중 종합 점수를 계산해
    프로관전러 PS 스타일의 티어(OP, S, A, B, C)를 부여합니다.
    """
    data = df.copy()

    # 수치형으로 사용할 주요 타격 지표 (데이터에 존재하는 컬럼만 자동 선택)
    candidate_weights = {
        "AVG": 0.30,  # 타율
        "H":   0.20,  # 안타
        "HR":  0.20,  # 홈런
        "RBI": 0.15,  # 타점
        "R":   0.15,  # 득점
    }
    weights = {col: w for col, w in candidate_weights.items() if col in data.columns}

    # 숫자로 변환 (문자열이나 결측치 '-' 처리)
    for col in weights:
        data[col] = pd.to_numeric(data[col], errors="coerce")

    data = data.dropna(subset=list(weights.keys())).copy()

    # Z-Score 계산
    z_score_sum = np.zeros(len(data))
    total_weight = sum(weights.values())

    for col, w in weights.items():
        mean = data[col].mean()
        std = data[col].std(ddof=0)
        z_col = f"Z_{col}"
        if std > 0:
            data[z_col] = (data[col] - mean) / std
        else:
            data[z_col] = 0.0
        z_score_sum += data[z_col] * (w / total_weight)

    data["종합_Z점수"] = np.round(z_score_sum, 3)

    # 백분위 기반 티어 부여 (상위 10% OP, 30% S, 60% A, 85% B, 나머지 C)
    q90 = data["종합_Z점수"].quantile(0.90)
    q70 = data["종합_Z점수"].quantile(0.70)
    q40 = data["종합_Z점수"].quantile(0.40)
    q15 = data["종합_Z점수"].quantile(0.15)

    def assign_tier(score):
        if score >= q90:
            return "OP"
        elif score >= q70:
            return "S"
        elif score >= q40:
            return "A"
        elif score >= q15:
            return "B"
        else:
            return "C"

    data["티어"] = data["종합_Z점수"].apply(assign_tier)
    data = data.sort_values("종합_Z점수", ascending=False).reset_index(drop=True)
    return data