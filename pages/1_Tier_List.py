import streamlit as st
import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.stats_engine import calculate_hitter_tiers, calculate_pitcher_tiers

st.set_page_config(page_title="KBO.GG - 선수 티어 리스트", page_icon="🏆", layout="wide")

st.title("🏆 KBO 선수 티어 리스트 (Z-Score 기반)")
st.caption("각 지표를 Z-Score로 표준화한 뒤 가중합 백분위로 OP~C 티어를 산정합니다.")

tab_hitter, tab_pitcher = st.tabs(["⚾ 타자 티어", "🔥 투수 티어"])

def render_tier_tab(csv_path, calc_func, front_priority, placeholder_text, key_prefix):
    try:
        raw_df = pd.read_csv(csv_path)
    except FileNotFoundError:
        st.error(f"'{csv_path}' 파일이 없습니다. 터미널에서 `python src/crawler.py`를 실행해 주세요.")
        return

    tier_df = calc_func(raw_df)

    col1, col2 = st.columns([2, 1])
    with col1:
        search = st.text_input("🔍 선수 이름 검색", placeholder=placeholder_text, key=f"{key_prefix}_search")
    with col2:
        selected_tiers = st.multiselect(
            "티어 필터",
            options=["OP", "S", "A", "B", "C"],
            default=["OP", "S", "A", "B", "C"],
            key=f"{key_prefix}_tier"
        )

    filtered = tier_df[tier_df["티어"].isin(selected_tiers)]
    if search and "선수명" in filtered.columns:
        filtered = filtered[filtered["선수명"].str.contains(search, case=False, na=False)]

    front_cols = [c for c in front_priority if c in filtered.columns]
    other_cols = [c for c in filtered.columns if c not in front_cols and not c.startswith("Z_")]
    display_cols = front_cols + other_cols

    st.subheader(f"📊 티어표 (총 {len(filtered)}명)")
    st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)

    st.subheader("📈 종합 Z-Score 분포")
    st.bar_chart(tier_df.set_index("선수명")["종합_Z점수"] if "선수명" in tier_df.columns else tier_df["종합_Z점수"])

with tab_hitter:
    st.info("적용 가중치: 타율(AVG) 30%, 안타(H) 20%, 홈런(HR) 20%, 타점(RBI) 15%, 득점(R) 15%")
    render_tier_tab(
        "data/kbo_hitter_stats.csv",
        calculate_hitter_tiers,
        ["티어", "종합_Z점수", "선수명", "팀명", "AVG", "H", "HR", "RBI", "R"],
        "예: 김도영, 구자욱, 양의지...",
        "hitter"
    )

with tab_pitcher:
    st.info("적용 가중치: 평균자책점(ERA, -) 35%, WHIP(-) 25%, 탈삼진(SO) 20%, 승(W) 15%, 세이브(SV) 5%")
    render_tier_tab(
        "data/kbo_pitcher_stats.csv",
        calculate_pitcher_tiers,
        ["티어", "종합_Z점수", "선수명", "팀명", "ERA", "WHIP", "SO", "W", "SV"],
        "예: 원태인, 곽빈, 박영현...",
        "pitcher"
    )