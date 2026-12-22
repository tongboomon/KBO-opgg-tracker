# ⚾ KBO.GG — KBO 데이터 분석 & 티어 트래커

KBO 공식 홈페이지 데이터를 수집·전처리하고, 통계 기법(Z-Score 표준화 등)을 Python으로 직접 구현해 **OP.GG / 프로관전러 PS 스타일의 티어·순위·예측 정보**를 제공하는 데이터 분석 웹 서비스입니다.

---

## 🎯 프로젝트 목적
* **통계·데이터 분석 역량의 실전 구현:** 단순 조회가 아닌 표준화(Z-Score), 백분위 기반 티어 산정, 승률·기대 승률 모델링을 코드로 직접 구현
* **End-to-End 파이프라인 구축:** 데이터 수집(Crawling) → 전처리·분석(Pandas/NumPy) → 시각화·웹 서비스화(Streamlit) 전 과정 경험

---

## 🛠 기술 스택 (Tech Stack)
* **Language:** Python
* **Data Collection:** `requests`, `lxml`
* **Data Analysis:** `pandas`, `numpy`
* **Web / Visualization:** `streamlit`
* **Version Control:** Git, GitHub Desktop

---

## 📊 주요 기능

### 1. 팀 순위 트래커 (`app.py`)
* KBO 공식 홈페이지 팀 순위 데이터 실시간 수집 및 CSV 저장
* 상위 1~3위 요약 카드, 팀명 검색 필터, 전체 순위표, 팀별 승률 비교 막대그래프 제공

### 2. Z-Score 기반 타자 티어 리스트 (`pages/1_Tier_List.py`)
단순 성적의 스케일 차이를 보정하기 위해 각 주요 타격 지표($AVG$, $H$, $HR$, $RBI$, $R$)를 **표준점수(Z-Score)**로 변환한 뒤 가중합을 계산하여 **OP · S · A · B · C 티어**를 부여합니다.

$$Z = \frac{x - \mu}{\sigma}$$

* **적용 가중치:** 타율(`AVG`) 30%, 안타(`H`) 20%, 홈런(`HR`) 20%, 타점(`RBI`) 15%, 득점(`R`) 15%
* **티어 컷라인 (백분위 기준):**
  * **OP:** 상위 10% 이상
  * **S:** 상위 10% ~ 30%
  * **A:** 상위 30% ~ 60%
  * **B:** 상위 60% ~ 85%
  * **C:** 하위 15%

---

## 🗂 프로젝트 구조

```text
KBO-opgg-tracker/
├── data/                        # 수집한 원본 CSV 데이터
│   ├── kbo_team_rank.csv
│   └── kbo_hitter_stats.csv
├── notebooks/                   # 통계 분석 과정 및 EDA (예정)
│   └── 01_pythagorean_eda.ipynb
├── pages/                       # Streamlit 멀티 페이지
│   ├── 1_Tier_List.py           # Z-Score 기반 타자 티어 리스트
│   └── 2_Match_Prediction.py    # 팀 간 승부 예측 (예정)
├── src/                         # 핵심 파이썬 모듈
│   ├── __init__.py
│   ├── crawler.py               # KBO 공식 기록 크롤링
│   ├── stats_engine.py          # Z-Score 티어 산정 및 통계 엔진
│   └── predictor.py             # 승부 예측 모델 (예정)
├── app.py                       # 메인 대시보드 화면
└── README.md