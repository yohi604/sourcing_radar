# Sourcing Radar (MVP)

임원 설득용 소싱 1페이지 리포트 MVP. 시장 데이터는 더미 Provider로 동작하며, 점수/리포트/결재 흐름을 먼저 고정합니다.

## 폴더 구조

```
sourcing_radar/
  app.py                # Streamlit UI
  scoring.py            # 점수 계산 공식
  data_providers.py     # 시장데이터 수집(더미 → 실데이터로 교체)
  report_pdf.py         # 1페이지 PDF 생성
  models.py             # 데이터 구조 (dataclass)
  requirements.txt
  README.md
```

## 실행 방법

```bash
cd sourcing_radar
pip install -r requirements.txt
streamlit run app.py
```

브라우저에서 `http://localhost:8501` 로 접속합니다.

## 더미 키워드

- **모니터**, **노트북거치대**, **무선청소기** → 키워드별 더미 시장 데이터 적용
- 그 외 키워드 → 기본 더미 값 사용

## 실데이터 연동

`data_providers.py` 의 `fetch_market_data(keyword)` 를 네이버 키워드 도구/제휴 API/크롤링 등으로 교체하면 됩니다.

## exe 만들기 (10분 컷)

PowerShell에서:

```powershell
cd D:\ai\research\sourcing_radar
pip install pyinstaller
.\build_exe.ps1
```

또는 한 번에 수동 실행:

```powershell
pip install pyinstaller --quiet
cd D:\ai\research\sourcing_radar
pyinstaller --onefile --name "SourcingRadar" --add-data "app.py;." --add-data "models.py;." --add-data "scoring.py;." --add-data "data_providers.py;." --add-data "report_pdf.py;." --hidden-import streamlit --hidden-import streamlit.web.cli --collect-all streamlit --collect-all reportlab run_launcher.py
```

**결과**: `dist\SourcingRadar.exe`  
실행하면 로그 창이 뜨고 브라우저가 http://localhost:8501 로 자동 오픈됩니다. 로그 창을 닫으면 서버도 종료됩니다.
