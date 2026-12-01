@echo off
cd /d "%~dp0"
docker info >nul 2>&1
if errorlevel 1 (
  echo Docker Desktop is not running. Open Docker Desktop, wait until it says "Engine running", then run this file again.
  pause & exit /b 1
)
if not exist .env ( echo Run 1_START.bat first. & pause & exit /b 1 )
echo Open http://localhost:8502 in your browser. Press Ctrl+C here when you finish.
docker compose run --rm -p 127.0.0.1:8502:8502 dashboard streamlit run tools/label_app.py --server.port 8502 --server.address 0.0.0.0
pause
