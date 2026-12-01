# Run guide (Windows 11)

## Requirements
Docker Desktop (WSL2 backend), ~10 GB free disk, internet for the first build. No NVIDIA GPU needed.

## Steps
1. Start Docker Desktop and wait until it says it is running.
2. `1_START.bat`: creates `.env` with a random database password, builds the images and starts PostgreSQL, Airflow and the dashboard. Airflow needs a few minutes before the UI answers.
3. `2_RUN_PIPELINE.bat`: type how many reviews to analyse (500 first, then 5000). It un-pauses and triggers the DAG `ai_for_feedback_etl`.
4. Watch http://localhost:8080 until all 10 tasks are green. The first run downloads the model.
5. Open http://localhost:8501. Reviews analysed appear in Overview; Pipeline health shows reconciliation.
6. Repeat step 3 to continue with the next pending reviews. Five consecutive green runs satisfy the reliability criterion.
7. `3_LABEL_REVIEWS.bat` → http://localhost:8502: label the 300 sample reviews (split rows between teammates, merge files in the sidebar). Then run the pipeline once more so the labeled reviews are evaluated and ground-truth metrics appear.
8. `4_EXPORT_REPORT.bat` writes `docs/results/evaluation_report.md`. Take screenshots into `docs/results/`.
9. `5_STOP.bat` stops the stack (data is kept).

## NVIDIA GPU (optional)
`docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build`

## Troubleshooting
| Problem | Fix |
|---|---|
| "Docker Desktop is not running" | Start it and wait. |
| Port 8080/8501/5433 busy | Change `AIRFLOW_PORT` / `DASHBOARD_PORT` in `.env`; stop other apps. |
| Airflow UI not ready | Wait 3–5 minutes; `docker compose logs airflow`. |
| Run is red at a quality gate | Open the task log; it lists the failed check (for example, too many failed rows). |
| Dashboard says warehouse is empty | Run step 3 and wait for green. |
| Start over completely | `docker compose down -v` (deletes the database and model cache). |
| Power BI | Connect to `localhost:5433`, database from `.env`, schema `dw`. |
