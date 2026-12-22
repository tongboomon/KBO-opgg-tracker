import streamlit as st
import pandas as pd
import sys
import os

# 루트 폴더 기준으로 src 모듈을 불러오기 위한 경로 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.stats_engine import calculate_hitter_tiers

st.set_page_config(page_title="KBO.GG - 타자 티어 리스트", page_icon="🏆", layout="wide")

st.title("🏆 KBO 타자 티어 리스트 (Z-Score 기반)")
st.caption("타율·안타·홈런·타점·득점을 Z-Score로 표준화한 뒤 가중합 백분위로 OP~C 티어를 산정합니다.")

try:
    raw_df = pd.read_csv("data/kbo_hitter_stats.csv")
except FileNotFoundError:
    st.error("'data/kbo_hitter_stats.csv' 파일이 없습니다. 먼저 터미널에서 `python src/crawler.py`를 실행해 주세요.")
    st.stop()

tier_df = calculate_hitter_tiers(raw_df)

# 상단 티어 필터 & 선수 검색
col1, col2 = st.columns([2, 1])
with col1:
    search = st.text_input("🔍 선수 이름 검색", placeholder="예: 김도영, 구자욱, 양의지...")
with col2:
    selected_tiers = st.multiselect(
        "티어 필터",
        options=["OP", "S", "A", "B", "C"],
        default=["OP", "S", "A", "B", "C"]
    )

filtered = tier_df[tier_df["티어"].isin(selected_tiers)]
if search and "선수명" in filtered.columns:
    filtered = filtered[filtered["선수명"].str.contains(search, case=False, na=False)]

# 보여줄 주요 컬럼 정리
front_cols = [c for c in ["티어", "종합_Z점수", "선수명", "팀명", "AVG", "H", "HR", "RBI", "R"] if c in filtered.columns]
other_cols = [c for c in filtered.columns if c not in front_cols and not c.startswith("Z_")]
display_cols = front_cols + other_cols

st.subheader(f"📊 티어표 (총 {len(filtered)}명)")
st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)

# Z-Score 분포 시각화
st.subheader("📈 종합 Z-Score 분포 (티어 컷라인 확인)")
st.bar_chart(tier_df.set_index("선수명")["종합_Z점수"] if "선수명" in tier_df.columns else tier_df["종합_Z점수"])