import streamlit as st
import pandas as pd

# 웹페이지 기본 설정 (탭 이름, 아이콘, 넓은 화면)
st.set_page_config(page_title="KBO.GG - 팀 순위 트래커", page_icon="⚾", layout="wide")

st.title("⚾ KBO.GG — 팀 순위 트래커")
st.caption("KBO 공식 홈페이지 데이터를 기반으로 한 OP.GG 스타일 전적 트래커")

# CSV 데이터 불러오기
@st.cache_data
def load_data():
    return pd.read_csv("data/kbo_team_rank.csv")

try:
    df = load_data()
except FileNotFoundError:
    st.error("'kbo_team_rank.csv' 파일이 없습니다. 먼저 터미널에서 `python crawler.py`를 실행해 주세요.")
    st.stop()

# 상단 요약 지표 (1위 팀, 2위 팀, 3위 팀)
st.subheader("🏆 현재 상위권 팀")
cols = st.columns(3)
for i in range(3):
    team = df.iloc[i]
    with cols[i]:
        st.metric(
            label=f"{team['순위']}위 {team['팀명']}",
            value=f"승률 {team['승률']}",
            delta=f"{team['승']}승 {team['패']}패 {team['무']}무"
        )

st.divider()

# 팀 검색 기능 (OP.GG 스타일 검색창)
search = st.text_input("🔍 팀 이름 검색", placeholder="예: KIA, 삼성, LG, 두산...")
if search:
    filtered_df = df[df["팀명"].str.contains(search, case=False)]
else:
    filtered_df = df

# 전체 순위표 표시
st.subheader("📊 전체 팀 순위표")
st.dataframe(filtered_df, use_container_width=True, hide_index=True)

# 간단한 승률 시각화 (막대그래프)
st.subheader("📈 팀별 승률 비교")
st.bar_chart(data=df.set_index("팀명")["승률"])