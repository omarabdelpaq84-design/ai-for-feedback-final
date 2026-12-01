@echo off
cd /d "%~dp0"
docker info >nul 2>&1
if errorlevel 1 (
  echo Docker Desktop is not running. Open Docker Desktop, wait until it says "Engine running", then run this file again.
  pause & exit /b 1
)
if not exist .env ( echo Run 1_START.bat first. & pause & exit /b 1 )
docker compose run --rm dashboard python tools/export_report.py
if errorlevel 1 ( echo Export failed. Run the pipeline at least once first. )
pause
