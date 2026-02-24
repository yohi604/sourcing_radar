# Sourcing Radar exe 빌드 (PowerShell)
# 사용법: .\build_exe.ps1

pip install pyinstaller --quiet

Set-Location $PSScriptRoot

pyinstaller --onefile --name "SourcingRadar" `
  --add-data "app.py;." `
  --add-data "models.py;." `
  --add-data "scoring.py;." `
  --add-data "data_providers.py;." `
  --add-data "report_pdf.py;." `
  --hidden-import "streamlit" `
  --hidden-import "streamlit.web.cli" `
  --collect-all streamlit `
  --collect-all reportlab `
  run_launcher.py

Write-Host ""
Write-Host "빌드 완료. exe 위치: dist\SourcingRadar.exe" -ForegroundColor Green
Write-Host "실행 시: 로그 창 + 브라우저 자동 오픈. 로그 창을 닫으면 서버 종료." -ForegroundColor Cyan
