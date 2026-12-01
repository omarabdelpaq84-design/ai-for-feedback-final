# Architecture

```mermaid
flowchart LR
  CSV[all_reviews_combined.csv] --> V[Validate + dedupe]
  V -->|invalid| ERR[(processing_errors)]
  V --> RAW[(raw_feedback)]
  RAW --> C[Clean text] --> M[HF 3-class model]
  M -->|failed| ERR
  M --> ENR[(enriched_feedback)]
  ENR --> DW[(dw star schema)]
  DW --> DASH[Streamlit dashboard]
  DW --> BI[Power BI]
  AF[Apache Airflow] -. schedules, retries, gates .-> V
  AF -.-> M
  AF -.-> DW
```

## DAG
`init_schema → start_run → ingest_csv → qg_ingestion → enrich_sentiment → qg_enrichment → load_warehouse → qg_warehouse → evaluate_model → finish_run`

## Star schema (`dw`)
`fact_review_sentiment` with `dim_date`, `dim_product`, `dim_sentiment`, `dim_model`, `dim_rating`; views feed the dashboard; `model_evaluation` stores accuracy, macro-F1 and per-class metrics against human labels and the star-rating proxy.

## Key decisions
- Three-class model required (binary models have no NEUTRAL); the pipeline refuses them.
- Data moves between tasks through PostgreSQL, not XCom; every step is idempotent so retries are safe.
- Each run enriches the next N pending reviews so CPU machines can finish in slices.
