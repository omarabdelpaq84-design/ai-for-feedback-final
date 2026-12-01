"""Writes docs/results/evaluation_report.md from the real contents of the database."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src.storage.db import connection  # noqa: E402

OUT = ROOT / "docs" / "results" / "evaluation_report.md"


def fetch(cur, sql):
    cur.execute(sql)
    return [c.name for c in cur.description], cur.fetchall()


def table(cols, rows):
    if not rows:
        return "_No data yet._\n"
    def cell(v):
        return " ".join(str("" if v is None else v).split()).replace("|", "/")
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(cell(v) for v in r) + " |" for r in rows]
    return "\n".join(lines) + "\n"


def main():
    parts = [f"# Evaluation and run report\n\nGenerated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC\n"]
    with connection() as conn, conn.cursor() as cur:
        _, statuses = fetch(cur, "SELECT status FROM processing_runs ORDER BY started_at DESC")
        streak = 0
        for (s,) in statuses:
            if s == "running":
                continue
            if s != "success":
                break
            streak += 1
        parts.append(f"## Reliability\n\nLatest consecutive successful runs: **{streak}** (target: 5)\n")
        parts.append("## Source reconciliation\n\n" + table(*fetch(cur, "SELECT * FROM v_source_reconciliation")))
        parts.append("## Pipeline runs\n\n" + table(*fetch(cur,
            "SELECT run_id, status, rows_received, rows_invalid, rows_duplicate, rows_inserted, rows_enriched,"
            " rows_failed, enrich_seconds, rows_per_sec, error_message FROM dw.v_pipeline_runs LIMIT 20")))

        _, evals = fetch(cur, """SELECT DISTINCT ON (model_id, reference) reference, model_id, n_reviews,
                                        accuracy, macro_f1, per_class
                                 FROM dw.model_evaluation ORDER BY model_id, reference, evaluated_at DESC""")
        parts.append("## Model evaluation\n")
        if not any(e[0] == "manual_labels" for e in evals):
            parts.append("> No human-labeled evaluation yet. The star-rating results are a proxy, not ground truth.\n")
        for ref, model, n, acc, f1, per_class in evals:
            per_class = json.loads(per_class) if isinstance(per_class, str) else per_class
            title = "Human labels (ground truth)" if ref == "manual_labels" else "Star-rating band (proxy only)"
            parts.append(f"### {title}\n\nModel `{model}` · reviews {n} · accuracy {acc} · macro-F1 {f1}\n")
            parts.append(table(["class", "precision", "recall", "f1", "support"],
                               [(c, v["precision"], v["recall"], v["f1"], v["support"]) for c, v in per_class.items()]))
            view, col = (("dw.v_model_vs_manual", "actual") if ref == "manual_labels"
                         else ("dw.v_model_vs_rating", "rating_band"))
            cur.execute(f"SELECT {col}, predicted, review_count FROM {view} WHERE model_id = %s", (model,))
            cm = {(a, p): c for a, p, c in cur.fetchall()}
            classes = ["NEGATIVE", "NEUTRAL", "POSITIVE"]
            parts.append("Confusion matrix (rows = reference, columns = predicted)\n\n" + table(
                ["reference \\ predicted"] + classes, [[a] + [cm.get((a, p), 0) for p in classes] for a in classes]))

        parts.append("## Disagreements with human labels (up to 15)\n\n" + table(*fetch(cur,
            "SELECT e.source_review_id, m.label AS human, e.sentiment AS model, LEFT(e.cleaned_text, 250) AS text"
            " FROM manual_labels m JOIN enriched_feedback e USING (source_review_id)"
            " WHERE m.label <> e.sentiment ORDER BY e.source_review_id LIMIT 15")))
        parts.append("## Latest processing errors\n\n" + table(*fetch(cur,
            "SELECT created_at, stage, source_review_id, attempt, reason FROM processing_errors"
            " ORDER BY created_at DESC LIMIT 20")))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(parts), encoding="utf-8")
    print(f"Report written to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
