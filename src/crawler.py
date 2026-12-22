import pandas as pd
import requests
from io import StringIO

def get_kbo_team_rank():
    # KBO 공식 홈페이지 팀 순위 페이지 주소
    url = "https://www.koreabaseball.com/Record/TeamRank/TeamRankDaily.aspx"
    
    # 브라우저에서 접속하는 것처럼 보이게 하는 헤더 설정
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    # 웹페이지 HTML 가져오기
    response = requests.get(url, headers=headers)
    response.raise_for_status()  # 접속 에러가 나면 바로 알려줌
    
    # HTML 안에 있는 표(table) 데이터를 pandas 데이터프레임으로 자동 변환
    tables = pd.read_html(StringIO(response.text))
    
    # 첫 번째 표가 팀 순위표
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

if __name__ == "__main__":
    print("KBO 팀 순위 데이터를 불러오는 중...")
    team_df = get_kbo_team_rank()
    team_df.to_csv("data/kbo_team_rank.csv", index=False, encoding="utf-8-sig")
    print("완료! 'data/kbo_team_rank.csv' 저장됨.")

    print("KBO 타자 기록 데이터를 불러오는 중...")
    hitter_df = get_kbo_hitter_stats()
    hitter_df.to_csv("data/kbo_hitter_stats.csv", index=False, encoding="utf-8-sig")
    print("완료! 'data/kbo_hitter_stats.csv' 저장됨.")