# AI FOR FEEDBACK

**AI-Enhanced Customer Feedback Data Pipeline** · DEPI Microsoft Data Engineer Track · Graduation Project 07

CSV reviews → validation and cleaning → Hugging Face 3-class sentiment → PostgreSQL → star-schema warehouse → Streamlit dashboard, orchestrated by Apache Airflow.

## Run it (Windows 11 + Docker Desktop)
1. Install and start **Docker Desktop**. Make sure internet is on (first build downloads PyTorch and the ~500 MB model).
2. Double-click `1_START.bat`, then wait a few minutes for Airflow.
3. Double-click `2_RUN_PIPELINE.bat` and type a number (start with 500).
4. Open http://localhost:8080 (Airflow) and watch the tasks turn green, then http://localhost:8501 (Dashboard).

Other files: `3_LABEL_REVIEWS.bat` (human labeling tool), `4_EXPORT_REPORT.bat` (writes `docs/results/evaluation_report.md` from real data), `5_STOP.bat`.
Full steps and troubleshooting: [docs/RUN_GUIDE.md](docs/RUN_GUIDE.md).

## Folder map
| Path | Content |
|---|---|
| `dags/` | Airflow DAG `ai_for_feedback_etl` (10 tasks) |
| `src/` | ingestion, cleaning, model wrapper, pipeline steps, DB helpers |
| `sql/` | schema, views, star-schema warehouse and incremental load |
| `dashboard/` | Streamlit dashboard (Overview, Products, Model evaluation, Pipeline health) |
| `tools/` | labeling app and report exporter |
| `tests/` | 14 tests (unit + PostgreSQL end-to-end + failure scenarios) |
| `data/labels/` | 300-review sample for human ground-truth labeling |
| `docs/` | run guide, architecture, report, presentation outline, original project document |
| `all_reviews_combined.csv` | 94,998 cleaned reviews (pipeline input) |

## Design guarantees
- Original text is kept; cleaned text is a separate field.
- Invalid rows go to `processing_errors`; a failed inference is **never** given a label.
- Re-running is idempotent (unique keys, upserts); every run reconciles received = invalid + duplicate + inserted.
- Quality gates stop a run when too many rows are invalid or fail (including rows left for retry).
- Model: `cardiffnlp/twitter-roberta-base-sentiment-latest` (POSITIVE / NEUTRAL / NEGATIVE). Scores are raw model output, not calibrated probabilities. Star ratings are a proxy, not ground truth.

## Data notes (read before presenting)
- 50,000 **food** reviews (Yelp, keyword-filtered, exactly 10,000 per star rating) and 44,998 **product** reviews (Amazon Beauty).
- Food `item_id` values are synthetic (one per review) and food has no dates, so product-level and monthly analyses use the product category only.
- The sampled rating balance means food and product sentiment shares are not directly comparable.

## Tests
```
pip install -r requirements.txt
pytest tests                                      # no database needed for unit tests
TEST_POSTGRES_DB=feedback_test pytest tests       # + end-to-end; DROPS all tables in that database
```
Never point `TEST_POSTGRES_DB` at your real database.

## Team
Omar Samir Abdelnabi Sharaf (Leader) · Sayed Badawy Farouk Ahmed (ingestion) · Omar Mahmoud Ahmed Omar Abdelbaq (AI/NLP) · Youssef Mohammed Ezzat (database) · Amr Yasser Elhabashy (Airflow, dashboard)
