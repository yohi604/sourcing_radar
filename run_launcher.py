import os
import sys
import subprocess
import webbrowser
import time

def resource_path(rel_path: str) -> str:
    # PyInstaller onefile 환경에서 포함된 파일 경로 접근
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, rel_path)
    return os.path.join(os.path.dirname(__file__), rel_path)

def main():
    # app.py 위치
    app_path = resource_path("app.py")

    # streamlit 실행 (브라우저 자동 오픈 옵션)
    cmd = [
        sys.executable, "-m", "streamlit", "run", app_path,
        "--server.headless=true",
        "--server.port=8501",
        "--browser.gatherUsageStats=false"
    ]

    # Streamlit 서버 실행
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    # 약간 기다렸다가 브라우저 열기
    time.sleep(1.5)
    webbrowser.open("http://localhost:8501")

    # 콘솔에 streamlit 로그 계속 출력 (창이 닫히면 서버 종료)
    try:
        for line in p.stdout:
            print(line, end="")
    except KeyboardInterrupt:
        pass
    finally:
        p.terminate()

if __name__ == "__main__":
    main()
