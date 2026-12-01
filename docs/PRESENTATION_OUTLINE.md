# Presentation outline (about 10 minutes)
1. Problem: unstructured feedback, duplicates, unreliable AI output.
2. Solution and architecture diagram (docs/ARCHITECTURE.md).
3. Data: sources, size, limitations (food has synthetic product IDs and no dates).
4. Cleaning and validation rules, with one rejected-row example.
5. Model choice: why 3 classes; scores are not probabilities.
6. Storage: raw / enriched / errors / star schema; idempotency and reconciliation.
7. Airflow DAG: screenshot, retries, quality gates.
8. **Live demo**: trigger a run, show green tasks, open dashboard.
9. Evaluation: human-labeled sample vs star-rating proxy, confusion matrix, error examples.
10. Testing and failure handling: failed row never labeled, DB-down, gate stops a bad run.
11. Limitations and future work. Team roles.

Likely questions: Why not just use star ratings? How do you avoid duplicates on re-run? What happens if the model crashes on one row? Why Airflow? Why is NEUTRAL hard?
