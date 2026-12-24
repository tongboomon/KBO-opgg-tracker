import time
import pandas as pd
import requests
from bs4 import BeautifulSoup
from io import StringIO

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}
BASE_URL = "https://www.koreabaseball.com"


def get_kbo_team_rank():
    url = f"{BASE_URL}/Record/TeamRank/TeamRankDaily.aspx"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()

    tables = pd.read_html(StringIO(response.text))
    return tables[0]


def fetch_player_profile(detail_href):
    """선수 상세 페이지에서 사진 URL 및 기본정보 추출"""
    profile = {
        "사진URL": "",
        "등번호": "-",
        "생년월일": "-",
        "포지션": "-",
        "투타": "-",
        "신장/체중": "-",
    }
    if not detail_href:
        return profile

    url = detail_href if detail_href.startswith("http") else f"{BASE_URL}{detail_href}"
    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")

        # 1. 선수 사진 추출
        img_tag = soup.select_one("div.photo img")
        if img_tag and img_tag.get("src"):
            src = img_tag["src"]
            if src.startswith("//"):
                profile["사진URL"] = "https:" + src
            elif src.startswith("/"):
                profile["사진URL"] = BASE_URL + src
            else:
                profile["사진URL"] = src

        # 2. 기본정보 추출 (등번호, 생년월일, 포지션, 신장/체중 등)
        info_ul = soup.select("div.player_info ul li")
        for li in info_ul:
            text = li.get_text(strip=True)
            if "등번호" in text:
                profile["등번호"] = text.split(":")[-1].strip()
            elif "생년월일" in text:
                profile["생년월일"] = text.split(":")[-1].strip()
            elif "포지션" in text:
                raw_pos = text.split(":")[-1].strip()
                # 예: "외야수(우투좌타)" 형태 분리
                if "(" in raw_pos and ")" in raw_pos:
                    profile["포지션"] = raw_pos.split("(")[0].strip()
                    profile["투타"] = raw_pos.split("(")[1].replace(")", "").strip()
                else:
                    profile["포지션"] = raw_pos
            elif "신장/체중" in text:
                profile["신장/체중"] = text.split(":")[-1].strip()
    except Exception as e:
        print(f"  [경고] 프로필 수집 실패 ({url}): {e}")

    return profile


def add_profiles_to_df(html_text, df):
    """기록 표 HTML에서 선수 상세 링크를 추출해 프로필 컬럼 병합"""
    soup = BeautifulSoup(html_text, "html.parser")
    rows = soup.select("table.tData01 tbody tr")

    profiles = []
    total = len(df)
    for idx, row in enumerate(rows[:total]):
        link = row.select_one("a[href*='playerId=']")
        href = link["href"] if link else ""
        player_name = df.iloc[idx]["선수명"]
        print(f"  [{idx + 1}/{total}] {player_name} 프로필 수집 중...")
        profiles.append(fetch_player_profile(href))
        time.sleep(0.15)  # 서버 부하 방지용 짧은 대기

    profile_df = pd.DataFrame(profiles)
    return pd.concat([df.reset_index(drop=True), profile_df], axis=1)


def get_kbo_hitter_stats():
    url = f"{BASE_URL}/Record/Player/HitterBasic/Basic1.aspx"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()

    tables = pd.read_html(StringIO(response.text))
    hitter_df = tables[0]
    return add_profiles_to_df(response.text, hitter_df)


def get_kbo_pitcher_stats():
    url = f"{BASE_URL}/Record/Player/PitcherBasic/Basic1.aspx"
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()

    tables = pd.read_html(StringIO(response.text))
    pitcher_df = tables[0]
    return add_profiles_to_df(response.text, pitcher_df)


if __name__ == "__main__":
    print("KBO 팀 순위 데이터를 불러오는 중...")
    team_df = get_kbo_team_rank()
    team_df.to_csv("data/kbo_team_rank.csv", index=False, encoding="utf-8-sig")
    print("완료! 'data/kbo_team_rank.csv' 저장됨.")

    print("KBO 타자 기록 및 프로필 데이터를 불러오는 중...")
    hitter_df = get_kbo_hitter_stats()
    hitter_df.to_csv("data/kbo_hitter_stats.csv", index=False, encoding="utf-8-sig")
    print("완료! 'data/kbo_hitter_stats.csv' 저장됨.")

    print("KBO 투수 기록 및 프로필 데이터를 불러오는 중...")
    pitcher_df = get_kbo_pitcher_stats()
    pitcher_df.to_csv("data/kbo_pitcher_stats.csv", index=False, encoding="utf-8-sig")
    print("완료! 'data/kbo_pitcher_stats.csv' 저장됨.")