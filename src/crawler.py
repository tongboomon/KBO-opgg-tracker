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

if __name__ == "__main__":
    print("KBO 팀 순위 데이터를 불러오는 중...")
    df = get_kbo_team_rank()
    print(df.to_string(index=False))
    
    # 나중에 분석하거나 웹에 띄우기 편하게 CSV 파일로 저장
    df.to_csv("data/kbo_team_rank.csv", index=False, encoding="utf-8-sig")
    print("\n완료! 'kbo_team_rank.csv' 파일로 저장되었습니다.")