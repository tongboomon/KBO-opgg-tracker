import pandas as pd
import requests
from io import StringIO

def get_kbo_team_rank():
    # KBO 공식 홈페이지 팀 순위 페이지 주소
    url = "https://www.koreabaseball.com/Record/TeamRank/TeamRankDaily.aspx"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    response = requests.get(url, headers=headers)
    response.raise_for_status()

    tables = pd.read_html(StringIO(response.text))
    team_rank_df = tables[0]
    return team_rank_df

def get_kbo_hitter_stats():
    # KBO 공식 홈페이지 타자 기록(기본) 페이지
    url = "https://www.koreabaseball.com/Record/Player/HitterBasic/Basic1.aspx"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    response = requests.get(url, headers=headers)
    response.raise_for_status()

    tables = pd.read_html(StringIO(response.text))
    hitter_df = tables[0]
    return hitter_df

def get_kbo_pitcher_stats():
    # KBO 공식 홈페이지 투수 기록(기본) 페이지
    url = "https://www.koreabaseball.com/Record/Player/PitcherBasic/Basic1.aspx"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    response = requests.get(url, headers=headers)
    response.raise_for_status()

    tables = pd.read_html(StringIO(response.text))
    pitcher_df = tables[0]
    return pitcher_df

if __name__ == "__main__":
    print("KBO 팀 순위 데이터를 불러오는 중...")
    team_df = get_kbo_team_rank()
    team_df.to_csv("data/kbo_team_rank.csv", index=False, encoding="utf-8-sig")
    print("완료! 'data/kbo_team_rank.csv' 저장됨.")

    print("KBO 타자 기록 데이터를 불러오는 중...")
    hitter_df = get_kbo_hitter_stats()
    hitter_df.to_csv("data/kbo_hitter_stats.csv", index=False, encoding="utf-8-sig")
    print("완료! 'data/kbo_hitter_stats.csv' 저장됨.")

    print("KBO 투수 기록 데이터를 불러오는 중...")
    pitcher_df = get_kbo_pitcher_stats()
    pitcher_df.to_csv("data/kbo_pitcher_stats.csv", index=False, encoding="utf-8-sig")
    print("완료! 'data/kbo_pitcher_stats.csv' 저장됨.")