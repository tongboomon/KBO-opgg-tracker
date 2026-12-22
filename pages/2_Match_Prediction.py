import streamlit as st
import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.predictor import predict_match

st.set_page_config(page_title="KBO.GG - 승부 예측", page_icon="🔮", layout="wide")

st.title("🔮 KBO 팀 간 승부 예측 (Log5 + 몬테카를로)")
st.caption("시즌 승률(70%)과 최근 10경기 흐름(30%)을 반영해 빌 제임스의 Log5 공식과 10,000회 시뮬레이션으로 승리 확률을 예측합니다.")

try:
    df = pd.read_csv("data/kbo_team_rank.csv")
except FileNotFoundError:
    st.error("'data/kbo_team_rank.csv' 파일이 없습니다. 먼저 `python src/crawler.py`를 실행해 주세요.")
    st.stop()

teams = df["팀명"].tolist()

col1, col2 = st.columns(2)
with col1:
    team_a = st.selectbox("🅰️ 팀 A 선택", teams, index=0)
with col2:
    default_b = 1 if len(teams) > 1 else 0
    team_b = st.selectbox("🅱️ 팀 B 선택", teams, index=default_b)

if team_a == team_b:
    st.warning("서로 다른 두 팀을 선택해 주세요.")
    st.stop()

row_a = df[df["팀명"] == team_a].iloc[0]
row_b = df[df["팀명"] == team_b].iloc[0]

n_sim = st.slider("몬테카를로 시뮬레이션 횟수", min_value=1000, max_value=50000, value=10000, step=1000)
res = predict_match(row_a, row_b, n_sim=n_sim)

st.divider()

# 승리 확률 카드
m1, m2 = st.columns(2)
with m1:
    st.metric(label=f"{team_a} 승리 확률", value=f"{res['prob_a']*100:.1f}%", delta=f"{res['wins_a']:,}승 / {n_sim:,}경기")
with m2:
    st.metric(label=f"{team_b} 승리 확률", value=f"{res['prob_b']*100:.1f}%", delta=f"{res['wins_b']:,}승 / {n_sim:,}경기")

# 확률 막대그래프 (Altair로 순서 고정 및 Y축 0~100% 고정)
import altair as alt

prob_df = pd.DataFrame({
    "팀": [team_a, team_b],
    "승리 확률(%)": [round(res["prob_a"] * 100, 2), round(res["prob_b"] * 100, 2)]
})

chart = alt.Chart(prob_df).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
    x=alt.X("팀:N", sort=[team_a, team_b], title=None, axis=alt.Axis(labelAngle=0)),
    y=alt.Y("승리 확률(%):Q", scale=alt.Scale(domain=[0, 100]), title="승리 확률 (%)"),
    color=alt.Color("팀:N", scale=alt.Scale(domain=[team_a, team_b], range=["#4DA3FF", "#FF6B6B"]), legend=None),
    tooltip=["팀", "승리 확률(%)"]
).properties(height=300)

st.altair_chart(chart, use_container_width=True)

# 근거 지표 비교표
st.subheader("📊 예측 근거 지표 비교")
compare_df = pd.DataFrame({
    "지표": ["현재 순위", "시즌 승률", "최근 10경기 승률(환산)", "보정 전력(시즌70+최근30)"],
    team_a: [f"{row_a['순위']}위", f"{row_a['승률']:.3f}", f"{res['recent_a']:.3f}", f"{res['adj_a']:.3f}"],
    team_b: [f"{row_b['순위']}위", f"{row_b['승률']:.3f}", f"{res['recent_b']:.3f}", f"{res['adj_b']:.3f}"],
})
st.dataframe(compare_df, use_container_width=True, hide_index=True)