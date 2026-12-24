import base64
from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="KBO.GG - 팀 순위 트래커", page_icon="⚾", layout="wide")

# ---------------------------------------------------------
# 0. OP.GG 스타일 다크 테마 CSS
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    .stApp {
        background-color: #1C1C1F;
        color: #FFFFFF;
    }
    section[data-testid="stSidebar"] {
        background-color: #282830;
    }
    .team-card {
        background-color: #282830;
        border: 1px solid #31313C;
        border-radius: 12px;
        padding: 18px;
        text-align: center;
        margin-bottom: 12px;
    }
    .team-logo-circle {
        width: 68px;
        height: 68px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 10px auto;
        font-size: 20px;
        font-weight: 900;
        color: #FFFFFF;
        box-shadow: 0 4px 10px rgba(0,0,0,0.4);
    }
    .team-rank-text {
        font-size: 13px;
        font-weight: 700;
        color: #9E9EB1;
        margin-bottom: 2px;
    }
    .team-name-text {
        font-size: 22px;
        font-weight: 800;
        color: #FFFFFF;
        margin-bottom: 6px;
    }
    .team-winrate-text {
        font-size: 26px;
        font-weight: 900;
        color: #FFFFFF;
        margin-bottom: 4px;
    }
    .team-record-text {
        font-size: 13px;
        color: #9E9EB1;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# 구단별 대표 색상 & 이니셜 아이콘(배지) 매핑
TEAM_COLORS = {
    "KIA": "#EA0029",
    "삼성": "#074CA1",
    "LG": "#C30452",
    "두산": "#131230",
    "KT": "#000000",
    "SSG": "#CE0E2D",
    "롯데": "#041E42",
    "한화": "#FF6600",
    "NC": "#315288",
    "키움": "#570514",
}

TEAM_ICONS = {
    "KIA": "KIA",
    "삼성": "SL",
    "LG": "LG",
    "두산": "OB",
    "KT": "KT",
    "SSG": "SSG",
    "롯데": "LT",
    "한화": "HH",
    "NC": "NC",
    "키움": "KW",
}
TEAM_FILE_KEYS = {
    "KIA": "kia",
    "삼성": "samsung",
    "LG": "lg",
    "두산": "doosan",
    "KT": "kt",
    "SSG": "ssg",
    "롯데": "lotte",
    "한화": "hanwha",
    "NC": "nc",
    "키움": "kiwoom",
}

def get_team_logo_html(team_name, bg_color, fallback_icon, size=68):
    key = TEAM_FILE_KEYS.get(team_name, team_name.lower())
    img_dir = Path("img")
    for ext in [".svg", ".png", ".jpg", ".jpeg", ".webp"]:
        logo_path = img_dir / f"{key}{ext}"
        if logo_path.exists():
            mime = "image/svg+xml" if ext == ".svg" else f"image/{ext.lstrip('.')}"
            if ext == ".jpg":
                mime = "image/jpeg"
            b64 = base64.b64encode(logo_path.read_bytes()).decode()
            return (
                f'<div style="width:{size}px; height:{size}px; margin:0 auto 10px auto; '
                f'display:flex; align-items:center; justify-content:center;">'
                f'<img src="data:{mime};base64,{b64}" '
                f'style="max-width:100%; max-height:100%; object-fit:contain;" />'
                f'</div>'
            )
    # 이미지 파일이 아직 없으면 기존 원형 배지 표시
    return (
        f'<div class="team-logo-circle" '
        f'style="background-color:{bg_color}; border: 2px solid #FFFFFF33;">'
        f'{fallback_icon}</div>'
    )


# ---------------------------------------------------------
# 1. 데이터 불러오기
# ---------------------------------------------------------
@st.cache_data
def load_data():
    return pd.read_csv("data/kbo_team_rank.csv")


try:
    df = load_data()
except FileNotFoundError:
    st.error("`data/kbo_team_rank.csv` 파일이 없습니다. 먼저 터미널에서 `python src/crawler.py`를 실행해 주세요.")
    st.stop()

st.title("⚾ KBO.GG - 팀 순위 트래커")
st.caption("KBO 공식 홈페이지 데이터를 기반으로 한 OP.GG 스타일 전적 트래커")

# ---------------------------------------------------------
# 2. 상단 상위 3개 팀 카드 (로고 아이콘 + 승률 + 승패)
# ---------------------------------------------------------
st.subheader("🏆 현재 상위권 팀")
cols = st.columns(3)
for i in range(3):
    team = df.iloc[i]
    t_name = str(team["팀명"]).strip()
    t_color = TEAM_COLORS.get(t_name, "#5383E8")
    t_icon = TEAM_ICONS.get(t_name, t_name[:2])
    logo_html = get_team_logo_html(t_name, t_color, t_icon, size=68)
    with cols[i]:
        card_html = (
            f'<div class="team-card" style="border-top: 4px solid {t_color};">'
            f'{logo_html}'
            f'<div class="team-rank-text">{team["순위"]}위</div>'
            f'<div class="team-name-text">{t_name}</div>'
            f'<div class="team-winrate-text">{float(team["승률"]):.3f}</div>'
            f'<div class="team-record-text">{team["승"]}승 {team["패"]}패 {team["무"]}무</div>'
            f'</div>'
        )
        st.markdown(card_html, unsafe_allow_html=True)

st.divider()

# ---------------------------------------------------------
# 3. 팀별 승률 비교 그래프 (높은 순 정렬 + 구단별 대표 색상 + 가로 라벨)
# ---------------------------------------------------------
st.subheader("📈 팀별 승률 비교 (높은 순)")

chart_df = df.sort_values("승률", ascending=False).copy()
chart_df["색상"] = chart_df["팀명"].map(lambda x: TEAM_COLORS.get(str(x).strip(), "#5383E8"))
chart_df["아이콘"] = chart_df["팀명"].map(lambda x: TEAM_ICONS.get(str(x).strip(), str(x)[:2]))
chart_df["base_y"] = 0.25  # 승률 그래프 하단 기준값

# 구단별 색상을 Altair scale에 고정 매핑
domain_teams = chart_df["팀명"].tolist()
range_colors = chart_df["색상"].tolist()

bar_chart = (
    alt.Chart(chart_df)
    .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
    .encode(
        x=alt.X(
            "팀명:N",
            sort=domain_teams,
            title=None,
            axis=alt.Axis(labelAngle=0, labelColor="#E2E2EC", labelFontSize=13),
        ),
        y=alt.Y(
            "승률:Q",
            title=None,
            scale=alt.Scale(domain=[0.25, 0.70]),
            axis=alt.Axis(labelColor="#9E9EB1", gridColor="#31313C"),
        ),
        y2="base_y:Q",
        color=alt.Color(
            "팀명:N",
            scale=alt.Scale(domain=domain_teams, range=range_colors),
            legend=None,
        ),
        tooltip=["순위", "팀명", "승률", "승", "패", "무", "게임차", "연속"],
    )
    .properties(height=360)
    .configure_view(strokeWidth=0)
)
st.altair_chart(bar_chart, use_container_width=True)

st.divider()

# ---------------------------------------------------------
# 4. 팀 검색 & 전체 팀 순위표 (맨 아래 배치)
# ---------------------------------------------------------
def get_logo_data_uri(team_name):
    key = TEAM_FILE_KEYS.get(str(team_name).strip(), str(team_name).lower())
    img_dir = Path("img")
    for ext in [".svg", ".png", ".jpg", ".jpeg", ".webp"]:
        logo_path = img_dir / f"{key}{ext}"
        if logo_path.exists():
            mime = "image/svg+xml" if ext == ".svg" else f"image/{ext.lstrip('.')}"
            if ext == ".jpg":
                mime = "image/jpeg"
            b64 = base64.b64encode(logo_path.read_bytes()).decode()
            return f"data:{mime};base64,{b64}"
    return None

st.subheader("📊 전체 팀 순위표")
search = st.text_input("🔍 팀 이름 검색", placeholder="예: KIA, 삼성, LG, 두산...")
filtered_df = df[df["팀명"].str.contains(search, case=False)] if search else df.copy()

# 로고 컬럼 추가
filtered_df.insert(1, "로고", filtered_df["팀명"].map(get_logo_data_uri))

st.dataframe(
    filtered_df,
    width="stretch",
    hide_index=True,
    column_config={
        "로고": st.column_config.ImageColumn("로고", width="small"),
    },
)