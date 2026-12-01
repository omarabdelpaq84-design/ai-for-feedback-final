@echo off
cd /d "%~dp0"
docker info >nul 2>&1
if errorlevel 1 (
  echo Docker Desktop is not running. Start it, wait until it is ready, then run this file again.
  pause & exit /b 1
)
if not exist .env (
  powershell -NoProfile -Command "$p = -join ((48..57)+(65..90)+(97..122) | Get-Random -Count 20 | ForEach-Object {[char]$_}); (Get-Content .env.example) -replace '^POSTGRES_PASSWORD=.*', ('POSTGRES_PASSWORD=' + $p) | Set-Content -Encoding ascii .env"
  if errorlevel 1 ( echo Could not create .env & pause & exit /b 1 )
  echo Created .env with a random database password. Keep this file.
)
echo Building and starting. The first time needs internet and can take a long time.
docker compose up -d --build
if errorlevel 1 ( echo Start failed. Read the messages above. & pause & exit /b 1 )
echo.
echo Airflow:   http://localhost:8080   (may need a few minutes to be ready)
echo Dashboard: http://localhost:8501
pause
