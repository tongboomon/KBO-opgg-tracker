from io import BytesIO
import base64
import streamlit as st
import pandas as pd
import requests
from PIL import Image, ImageChops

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

st.set_page_config(page_title="KBO.GG - 선수 프로필", page_icon="👤", layout="wide")

# ---------------------------------------------------------
# 1. 데이터 불러오기 (기존 data/ 폴더의 CSV 파일명에 맞게 수정)
# ---------------------------------------------------------
@st.cache_data
def load_player_data():
    # 실제 data/ 폴더에 저장된 타자/투수 CSV 파일명으로 맞춰주세요.
    hitter_df = pd.read_csv("data/kbo_hitter_stats.csv")
    pitcher_df = pd.read_csv("data/kbo_pitcher_stats.csv")
    return hitter_df, pitcher_df

try:
    hitter_df, pitcher_df = load_player_data()
except FileNotFoundError:
    st.error("`data/` 폴더에 타자/투수 CSV 파일이 없습니다. 파일명을 확인해 주세요.")
    st.stop()

# ---------------------------------------------------------
# 2. 선수 검색 & 포지션 선택 (URL 파라미터 연동)
# ---------------------------------------------------------
query_params = st.query_params
default_type = query_params.get("type", "타자")
default_name = query_params.get("name", None)

st.sidebar.header("🔍 선수 검색")
player_type = st.sidebar.radio(
    "포지션 선택",
    ["타자", "투수"],
    index=0 if default_type == "타자" else 1
)

df = hitter_df if player_type == "타자" else pitcher_df

# 선수명 컬럼 자동 감지 (보통 '선수명' 또는 'name')
name_col = "선수명" if "선수명" in df.columns else df.columns[0]
player_list = df[name_col].dropna().unique().tolist()

default_idx = player_list.index(default_name) if default_name in player_list else 0
selected_player = st.sidebar.selectbox("선수 선택", player_list, index=default_idx)

# 선택된 선수를 URL에 반영 (링크 공유 시 바로 해당 선수 페이지로 이동)
st.query_params["type"] = player_type
st.query_params["name"] = selected_player

player = df[df[name_col] == selected_player].iloc[0]

# ---------------------------------------------------------
# 3. 프로필 상단: 사진 + 기본정보
# ---------------------------------------------------------
st.title(f"⚾ {selected_player} ({player_type})")

# 비율을 [1, 2.5]로 조정해 사진과 기본 정보 사이 여백 축소
col_img, col_info = st.columns([1, 2.5], vertical_alignment="center")

# 팀 컬러 매핑 (없으면 기본 회색)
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
team_name = str(player.get("팀명", player.get("팀", "-"))).strip()
border_color = TEAM_COLORS.get(team_name, "#555555")

with col_img:
    img_url = str(player.get("사진URL", "")).strip()
    if img_url.startswith("http"):
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Referer": "https://www.koreabaseball.com/",
            }
            img_res = requests.get(img_url, headers=headers, timeout=10, verify=False)
            if img_res.status_code == 200:
                cropped_bytes = trim_whitespace(img_res.content)
                img_b64 = base64.b64encode(cropped_bytes).decode()
                st.markdown(
                    f"""
                    <div style="display:flex; justify-content:center;">
                        <div style="width:200px; height:240px; overflow:hidden;
                                    border-radius:16px; border:3px solid {border_color};
                                    box-shadow:0 4px 12px rgba(0,0,0,0.4); background-color:#ffffff;">
                            <img src="data:image/jpeg;base64,{img_b64}"
                                 style="width:100%; height:100%; object-fit:cover; object-position:top center;" />
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.warning(f"사진 요청 실패 (상태코드: {img_res.status_code})")
        except Exception as e:
            st.warning(f"사진 로딩 오류: {e}")
    else:
        st.image("https://via.placeholder.com/200x240.png?text=No+Photo", width=200)
with col_info:
    st.subheader("📋 기본 정보")
    # 없는 컬럼은 '-'로 안전하게 표시
    team = player.get("팀명", player.get("팀", "-"))
    back_num = player.get("등번호", "-")
    birth = player.get("생년월일", "-")
    pos = player.get("포지션", player_type)
    hand = player.get("투타", "-")
    phys = player.get("신장/체중", "-")

    info_cols = st.columns(3)
    info_cols[0].markdown(f"**소속팀:** {team}")
    info_cols[1].markdown(f"**등번호:** {back_num}")
    info_cols[2].markdown(f"**포지션:** {pos}")

    info_cols2 = st.columns(3)
    info_cols2[0].markdown(f"**생년월일:** {birth}")
    info_cols2[1].markdown(f"**투타:** {hand}")
    info_cols2[2].markdown(f"**체격:** {phys}")

st.divider()

# ---------------------------------------------------------
# 4. 핵심 스탯 카드 (타자 / 투수 분기)
# ---------------------------------------------------------
st.subheader("📊 시즌 핵심 스탯")

if player_type == "타자":
    # CSV에 있는 TB(루타)와 AB(타수)로 장타율(SLG) 자동 계산
    ab = float(player.get("AB", 0))
    tb = float(player.get("TB", 0))
    slg = f"{tb / ab:.3f}" if ab > 0 else "-"

    metrics = [
        ("타율 (AVG)", player.get("AVG", "-")),
        ("홈런 (HR)", player.get("HR", "-")),
        ("타점 (RBI)", player.get("RBI", "-")),
        ("안타 (H)", player.get("H", "-")),
        ("장타율 (SLG)", slg),
    ]
else:
    metrics = [
        ("평균자책점 (ERA)", player.get("ERA", "-")),
        ("승-패", f"{player.get('W', '-')}-{player.get('L', '-')}"),
        ("탈삼진 (SO)", player.get("SO", "-")),
        ("이닝 (IP)", player.get("IP", "-")),
        ("WHIP", player.get("WHIP", "-")),
    ]

m_cols = st.columns(len(metrics))
for col, (label, val) in zip(m_cols, metrics):
    col.metric(label=label, value=val)

st.divider()

# ---------------------------------------------------------
# 5. 상세 기록 전체 표 (에러 & 경고 해결)
# ---------------------------------------------------------
st.subheader("📑 전체 기록 데이터")
detail_df = player.drop(labels=["사진URL"], errors="ignore").astype(str).to_frame(name="기록")
st.dataframe(detail_df, width="stretch")
def trim_whitespace(img_bytes):
    img = Image.open(BytesIO(img_bytes)).convert("RGB")
    bg = Image.new("RGB", img.size, (255, 255, 255))
    diff = ImageChops.difference(img, bg)
    # 아주 연한 회색/노이즈 여백도 무시하도록 임계값 적용
    diff = diff.point(lambda x: 0 if x < 15 else 255)
    bbox = diff.getbbox()
    if bbox:
        img = img.crop(bbox)
    out = BytesIO()
    img.save(out, format="JPEG", quality=95)
    return out.getvalue()