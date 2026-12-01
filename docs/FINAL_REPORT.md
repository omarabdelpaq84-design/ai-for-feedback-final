# Final report – AI FOR FEEDBACK

## 1. Problem and goal
Customer reviews are unstructured and noisy. The project builds a repeatable pipeline that preserves the raw text, labels sentiment with a pre-trained 3-class model, stores traceable results and exposes them in a dashboard.

## 2. Data
94,998 reviews: 50,000 food (Yelp subset, 10,000 per star rating, no date, synthetic item IDs) and 44,998 product (Amazon Beauty, 2002–2023, 6,411 products). No empty texts or duplicate IDs. Limitations are in README "Data notes".

## 3. Method
Chunked CSV read with schema and row validation → text normalisation (HTML, URLs, escaped line breaks; negation and punctuation kept) → `cardiffnlp/twitter-roberta-base-sentiment-latest` → PostgreSQL raw/enriched/error tables → incremental star-schema load → dashboard. Airflow adds scheduling, retries and four quality gates.

## 4. Testing
14 automated tests: validation, cleaning, label mapping, metrics, failure isolation, idempotent re-runs, database-down, quality-gate blocking, and a gate that fails when every inference fails. A full-file run with a stub classifier on 94,998 rows reconciled with zero differences.

## 5. Results (fill from `docs/results/evaluation_report.md`)
| Item | Value |
|---|---|
| Reviews enriched | _from your run_ |
| Consecutive successful runs | _from your run_ |
| Accuracy / macro-F1 vs human labels | _after labeling the 300 reviews_ |
| Accuracy / macro-F1 vs star rating (proxy) | _from your run_ |
| Inference speed (reviews/s, your machine) | _from Pipeline health_ |

Add screenshots: Airflow green DAG, dashboard tabs, confusion matrix.

## 6. Limitations
Star ratings are not ground truth; scores are not calibrated; English only; food and product samples are not natural distributions; CPU inference on all 95k reviews takes hours.

## 7. Future work
LLM/LangChain extraction of issue types, real food business IDs, incremental ingestion of new files.
