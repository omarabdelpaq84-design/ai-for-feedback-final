@echo off
cd /d "%~dp0"
docker info >nul 2>&1
if errorlevel 1 (
  echo Docker Desktop is not running. Open Docker Desktop, wait until it says "Engine running", then run this file again.
  pause & exit /b 1
)
if not exist .env ( echo Run 1_START.bat first. & pause & exit /b 1 )
set ROWS=
set /p ROWS=How many reviews to analyse in this run? [500] 
if "%ROWS%"=="" set ROWS=500
echo %ROWS%| findstr /r "^[0-9][0-9]*$" >nul
if errorlevel 1 ( echo Please type a number. & pause & exit /b 1 )
docker compose exec -T airflow airflow dags unpause ai_for_feedback_etl
if errorlevel 1 ( echo Airflow is not ready yet. Wait a few minutes after 1_START and try again. & pause & exit /b 1 )
docker compose exec -T airflow airflow dags trigger ai_for_feedback_etl --conf "{\"max_rows\": %ROWS%}"
if errorlevel 1 ( echo Trigger failed. Read the messages above. & pause & exit /b 1 )
echo.
echo Run queued. Follow it at http://localhost:8080 until every task is green.
echo The first time you unpause, Airflow may also start one scheduled run. This is expected.
pause
