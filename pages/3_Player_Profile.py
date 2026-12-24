import altair as alt
from io import BytesIO
import base64
import numpy as np
import pandas as pd
import requests
import streamlit as st
from PIL import Image, ImageChops

st.set_page_config(page_title="KBO.GG - 선수 프로필", page_icon="⚾", layout="wide")

# ---------------------------------------------------------
# 0. OP.GG 스타일 커스텀 CSS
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
    .opgg-profile-card {
        background-color: #282830;
        border: 1px solid #31313C;
        border-radius: 12px;
        padding: 24px;
        display: flex;
        align-items: center;
        gap: 28px;
        margin-bottom: 20px;
    }
    /* 사진 컨테이너 + 우측 상단 티어 배지 */
    .opgg-photo-container {
        position: relative;
        width: 140px;
        height: 160px;
        flex-shrink: 0;
    }
    .opgg-photo-wrap {
        width: 100%;
        height: 100%;
        border-radius: 12px;
        overflow: hidden;
        background-color: #FFFFFF;
        box-shadow: 0 4px 10px rgba(0,0,0,0.35);
    }
    .opgg-photo-wrap img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        object-position: top center;
    }
    .opgg-corner-badge {
        position: absolute;
        top: -8px;
        right: -8px;
        padding: 4px 8px;
        border-radius: 8px;
        font-size: 12px;
        font-weight: 900;
        box-shadow: 0 2px 8px rgba(0,0,0,0.5);
        border: 2px solid #1C1C1F;
        z-index: 10;
    }
    .opgg-name-row {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 6px;
    }
    .opgg-player-name {
        font-size: 32px;
        font-weight: 800;
        color: #FFFFFF;
        margin: 0;
    }
    .opgg-badge {
        color: #FFFFFF;
        font-size: 13px;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 6px;
    }
    .opgg-sub-info {
        color: #9E9EB1;
        font-size: 14px;
        margin-top: 8px;
        display: flex;
        flex-wrap: wrap;
        gap: 16px;
    }
    .opgg-sub-info span b {
        color: #E2E2EC;
    }
    /* 클릭 가능한 스탯 버튼(Streamlit button 커스텀) */
    div.stButton > button {
        width: 100%;
        background-color: #282830;
        border: 1px solid #31313C;
        border-radius: 10px;
        padding: 14px 10px;
        color: #FFFFFF;
        font-weight: 700;
        transition: all 0.15s ease;
    }
    div.stButton > button:hover {
        border-color: #5383E8;
        background-color: #31313C;
    }
    div.stButton > button[kind="primary"] {
        background-color: #2F3E5E;
        border: 2px solid #5383E8;
        color: #FFFFFF;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def trim_whitespace(img_bytes):
    img = Image.open(BytesIO(img_bytes)).convert("RGB")
    bg = Image.new("RGB", img.size, (255, 255, 255))
    diff = ImageChops.difference(img, bg)
    diff = diff.point(lambda x: 0 if x < 15 else 255)
    bbox = diff.getbbox()
    if bbox:
        img = img.crop(bbox)
    out = BytesIO()
    img.save(out, format="JPEG", quality=95)
    return out.getvalue()


@st.cache_data(ttl=3600)
def fetch_photo_b64(img_url):
    if not img_url or not img_url.startswith("http"):
        return None
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Referer": "https://www.koreabaseball.com/",
        }
        res = requests.get(img_url, headers=headers, timeout=10, verify=False)
        if res.status_code == 200:
            cropped = trim_whitespace(res.content)
            return base64.b64encode(cropped).decode()
    except Exception:
        return None
    return None


@st.cache_data
def load_player_data():
    hitter_df = pd.read_csv("data/kbo_hitter_stats.csv")
    pitcher_df = pd.read_csv("data/kbo_pitcher_stats.csv")
    # 장타율(SLG) 컬럼 미리 계산
    if "TB" in hitter_df.columns and "AB" in hitter_df.columns:
        hitter_df["SLG"] = (hitter_df["TB"] / hitter_df["AB"].replace(0, pd.NA)).round(3)
    return hitter_df, pitcher_df


try:
    hitter_df, pitcher_df = load_player_data()
except FileNotFoundError:
    st.error("`data/` 폴더에 타자/투수 CSV 파일이 없습니다. 파일명을 확인해 주세요.")
    st.stop()

# ---------------------------------------------------------
# 1. 사이드바 검색 & URL 파라미터 연동
# ---------------------------------------------------------
query_params = st.query_params
default_type = query_params.get("type", "타자")
default_name = query_params.get("name", None)

st.sidebar.header("🔍 KBO.GG 검색")
player_type = st.sidebar.radio(
    "포지션 선택",
    ["타자", "투수"],
    index=0 if default_type == "타자" else 1,
)

df = hitter_df if player_type == "타자" else pitcher_df
name_col = "선수명" if "선수명" in df.columns else df.columns[0]
player_list = df[name_col].dropna().unique().tolist()

default_idx = player_list.index(default_name) if default_name in player_list else 0
selected_player = st.sidebar.selectbox("선수 선택", player_list, index=default_idx)

st.query_params["type"] = player_type
st.query_params["name"] = selected_player

player = df[df[name_col] == selected_player].iloc[0]

# 포지션이 바뀌면 기본 선택 스탯 초기화
if st.session_state.get("last_type") != player_type:
    st.session_state["last_type"] = player_type
    st.session_state["selected_stat"] = "AVG" if player_type == "타자" else "ERA"

# 팀 컬러 매핑
TEAM_COLORS = {
    "KIA": "#EA0029", "삼성": "#074CA1", "LG": "#C30452", "두산": "#131230",
    "KT": "#222222", "SSG": "#CE0E2D", "롯데": "#041E42", "한화": "#FF6600",
    "NC": "#315288", "키움": "#570514",
}

team = str(player.get("팀명", player.get("팀", "-"))).strip()
border_color = TEAM_COLORS.get(team, "#5383E8")
back_num = player.get("등번호", "-")
birth = player.get("생년월일", "-")
pos = player.get("포지션", player_type)
hand = player.get("투타", "-")
phys = player.get("신장/체중", "-")
rank = player.get("순위", "-")

# 순위 기반 티어 배지 (OP.GG 챔피언 티어 스타일: OP / S / A / B / C)
try:
    r_int = int(rank)
    if r_int <= 3:
        tier_short, tier_style = "OP", "background-color:#E84057; color:#FFFFFF;"
    elif r_int <= 10:
        tier_short, tier_style = "S", "background-color:#F4C874; color:#1C1C1F;"
    elif r_int <= 18:
        tier_short, tier_style = "A", "background-color:#5383E8; color:#FFFFFF;"
    elif r_int <= 25:
        tier_short, tier_style = "B", "background-color:#00BDA7; color:#FFFFFF;"
    else:
        tier_short, tier_style = "C", "background-color:#9E9EB1; color:#1C1C1F;"
except Exception:
    tier_short, tier_style = "-", "background-color:#555555; color:#FFFFFF;"

# ---------------------------------------------------------
# 2. 상단 OP.GG 프로필 배너 카드 (사진 우측 상단에 티어 배지)
# ---------------------------------------------------------
img_url = str(player.get("사진URL", "")).strip()
img_b64 = fetch_photo_b64(img_url)
if img_b64:
    img_html = f'<img src="data:image/jpeg;base64,{img_b64}" />'
else:
    img_html = '<img src="https://via.placeholder.com/140x160.png?text=No+Photo" />'

banner_html = (
    f'<div class="opgg-profile-card">'
    f'<div class="opgg-photo-container">'
    f'<div class="opgg-photo-wrap" style="border: 3px solid {border_color};">{img_html}</div>'
    f'<div class="opgg-corner-badge" style="{tier_style}">{tier_short} · #{rank}</div>'
    f'</div>'
    f'<div>'
    f'<div class="opgg-name-row">'
    f'<p class="opgg-player-name">{selected_player}</p>'
    f'<span class="opgg-badge" style="background-color:{border_color};">{team} · {back_num}</span>'
    f'</div>'
    f'<div class="opgg-sub-info">'
    f'<span>포지션 <b>{pos}</b></span>'
    f'<span>투타 <b>{hand}</b></span>'
    f'<span>생년월일 <b>{birth}</b></span>'
    f'<span>체격 <b>{phys}</b></span>'
    f'</div>'
    f'</div>'
    f'</div>'
)
st.markdown(banner_html, unsafe_allow_html=True)

# ---------------------------------------------------------
# 3. 클릭 가능한 5칸 핵심 스탯 버튼 (기본값: 타율 AVG / 투수 ERA)
# ---------------------------------------------------------
if player_type == "타자":
    stat_items = [
        ("AVG", "타율 (AVG)", f"{float(player.get('AVG', 0)):.3f}"),
        ("SLG", "장타율 (SLG)", f"{float(player.get('SLG', 0)):.3f}"),
        ("HR", "홈런 (HR)", f"{player.get('HR', '-')}"),
        ("RBI", "타점 (RBI)", f"{player.get('RBI', '-')}"),
        ("H", "안타 (H)", f"{player.get('H', '-')}"),
    ]
else:
    stat_items = [
        ("ERA", "평균자책점 (ERA)", f"{player.get('ERA', '-')}"),
        ("W", "승 (W)", f"{player.get('W', '-')}"),
        ("SO", "탈삼진 (SO)", f"{player.get('SO', '-')}"),
        ("IP", "이닝 (IP)", f"{player.get('IP', '-')}"),
        ("WHIP", "WHIP", f"{player.get('WHIP', '-')}"),
    ]

if "selected_stat" not in st.session_state:
    st.session_state["selected_stat"] = stat_items[0][0]

btn_cols = st.columns(len(stat_items))
for col, (key, label, val) in zip(btn_cols, stat_items):
    is_active = st.session_state["selected_stat"] == key
    if col.button(
        f"{label}\n\n{val}",
        key=f"btn_{key}",
        type="primary" if is_active else "secondary",
        use_container_width=True,
    ):
        st.session_state["selected_stat"] = key
        st.rerun()

selected_stat = st.session_state["selected_stat"]
selected_label = next(lbl for k, lbl, _ in stat_items if k == selected_stat)

st.divider()

# ---------------------------------------------------------
# 4. 선택된 스탯의 그래프 (Altair: 높은순 정렬 + 빨간색 강조 + 가로 라벨 + y축 범위 조정)
# ---------------------------------------------------------
# 타율/장타율은 y축 범위를 현실적인 구간으로 설정
if selected_stat == "AVG":
    y_scale = alt.Scale(domain=[0.15, 0.40])
elif selected_stat == "SLG":
    y_scale = alt.Scale(domain=[0.25, 0.75])
else:
    y_scale = alt.Undefined

col_comp, col_monthly = st.columns(2)

with col_comp:
    st.subheader(f"📊 {selected_label} 선수 간 비교 (상위 10명)")
    if selected_stat in df.columns and pd.api.types.is_numeric_dtype(df[selected_stat]):
        ascending = selected_stat in ["ERA", "WHIP"]
        top_df = df.sort_values(selected_stat, ascending=ascending).head(10).copy()
        if selected_player not in top_df[name_col].values:
            top_df = pd.concat([top_df, df[df[name_col] == selected_player]])
            top_df = top_df.sort_values(selected_stat, ascending=ascending)

        top_df["is_selected"] = top_df[name_col] == selected_player

    # 막대 바닥 기준값 설정
        # 막대 바닥 기준값 및 y축 범위 설정 (천장에 닿지 않도록 상한 여유 확보)
        if selected_stat == "AVG":
            y_scale = alt.Scale(domain=[0.15, 0.45])
            base_y = 0.15
        elif selected_stat == "SLG":
            y_scale = alt.Scale(domain=[0.25, 0.85])
            base_y = 0.25
        else:
            y_scale = alt.Undefined
            base_y = 0

        top_df["base_y"] = base_y

        bar_chart = (
            alt.Chart(top_df)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X(
                    f"{name_col}:N",
                    sort=top_df[name_col].tolist(),
                    title=None,
                    axis=alt.Axis(labelAngle=0, labelColor="#E2E2EC"),
                ),
                y=alt.Y(
                    f"{selected_stat}:Q",
                    title=None,
                    scale=y_scale,
                    axis=alt.Axis(labelColor="#9E9EB1", gridColor="#31313C"),
                ),
                y2="base_y:Q",
                color=alt.condition(
                    alt.datum.is_selected,
                    alt.value("#E84057"),
                    alt.value("#5383E8"),
                ),
                tooltip=[name_col, selected_stat],
            )
            .properties(height=320)
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(bar_chart, use_container_width=True)
    else:
        st.info("이 항목은 숫자 비교 그래프를 지원하지 않습니다.")

with col_monthly:
    st.subheader(f"📈 {selected_label} 월별 기록 추이 (예시)")
    if selected_stat in df.columns and pd.api.types.is_numeric_dtype(df[selected_stat]):
        months = ["4월", "5월", "6월", "7월", "8월", "9월"]
        base_val = float(player[selected_stat])
        seed = sum(ord(c) for c in selected_player) + sum(ord(c) for c in selected_stat)
        rng = np.random.default_rng(seed)

        if selected_stat in ["AVG", "SLG", "ERA", "WHIP"]:
            trend = base_val * (1 + rng.uniform(-0.12, 0.12, size=len(months)))
            trend = np.round(trend, 3)
        else:
            # 누적 성적(홈런, 타점, 안타, 승, 탈삼진 등)은 정수 기반 월별 누적합으로 계산
            weights = rng.dirichlet(np.ones(len(months)))
            monthly_counts = np.round(base_val * weights).astype(int)
            # 반올림 오차를 마지막 달(9월)에 보정해서 최종 합계가 실제 기록과 정확히 일치하게 맞춤
            monthly_counts[-1] += int(base_val) - int(monthly_counts.sum())
            trend = np.cumsum(monthly_counts)

        monthly_df = pd.DataFrame({"월": months, selected_label: trend})

        line_chart = (
            alt.Chart(monthly_df)
            .mark_line(point=True, color="#E84057", strokeWidth=3, clip=True)
            .encode(
                x=alt.X(
                    "월:N",
                    sort=months,
                    title=None,
                    axis=alt.Axis(labelAngle=0, labelColor="#E2E2EC"),
                ),
                y=alt.Y(
                    f"{selected_label}:Q",
                    title=None,
                    scale=y_scale,
                    axis=alt.Axis(labelColor="#9E9EB1", gridColor="#31313C"),
                ),
                tooltip=["월", selected_label],
            )
            .properties(height=320)
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(line_chart, use_container_width=True)
        st.caption("※ 현재 CSV에 월별 데이터가 없어 시즌 기록 기반 예시 추이로 표시됩니다.")
    else:
        st.info("이 항목은 월별 추이 그래프를 지원하지 않습니다.")