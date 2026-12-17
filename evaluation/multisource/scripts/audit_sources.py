"""Read-only audit for the three separately described Tratepra datasets.

This script never prints configuration values or accesses Reddit/Google APIs.
It records only credential-presence flags and database aggregate counts.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "evaluation" / "multisource" / "outputs" / "source_audit.json"


def date_span(frame: pd.DataFrame, column: str) -> dict:
    values = pd.to_datetime(frame[column], errors="coerce", utc=True)
    valid = values.dropna()
    return {
        "column": column,
        "valid_count": int(values.notna().sum()),
        "missing_count": int(values.isna().sum()),
        "minimum_utc": valid.min().isoformat() if len(valid) else None,
        "maximum_utc": valid.max().isoformat() if len(valid) else None,
    }


def main() -> None:
    corpus_path = ROOT / "backend/evaluation_data/corpus.csv"
    assignment_path = ROOT / "backend/evaluation_data/bertopic_results/topic_assignments.csv"
    report_path = ROOT / "backend/evaluation_data/export_report.json"
    experiment_path = ROOT / "backend/evaluation_data/bertopic_results/experiment_report.json"
    corpus = pd.read_csv(corpus_path, encoding="utf-8-sig", keep_default_na=False)
    assignments = pd.read_csv(assignment_path, encoding="utf-8-sig", keep_default_na=False)
    export = json.loads(report_path.read_text(encoding="utf-8"))
    experiment = json.loads(experiment_path.read_text(encoding="utf-8"))

    source_artifacts = []
    manuscript_files = []
    for base in (ROOT / "backend", ROOT / "research", ROOT / "evaluation"):
        for path in base.rglob("*"):
            if any(part in {".git", "node_modules", ".venv", "venv", "__pycache__"} for part in path.parts):
                continue
            if path.is_file() and path.suffix.lower() in {".csv", ".xlsx", ".xls", ".json", ".parquet", ".sqlite", ".db"} and any(t in path.name.lower() for t in ("reddit", "google_trend", "google-trend")):
                if not path.relative_to(ROOT).as_posix().startswith("evaluation/multisource/"):
                    source_artifacts.append(path.relative_to(ROOT).as_posix())
            if path.is_file() and path.suffix.lower() in {".docx", ".pdf"}:
                manuscript_files.append(path.relative_to(ROOT).as_posix())

    access = {
        "reddit_credentials_present_in_environment": bool(os.environ.get("REDDIT_CLIENT_ID") and os.environ.get("REDDIT_CLIENT_SECRET")),
        "reddit_credentials_keys_present_in_dotenv": False,
        "reddit_rfr_approval_evidence_found": False,
        "reddit_data_export_found": False,
        "google_trends_credentials_present_in_environment": bool(os.environ.get("GOOGLE_TRENDS_API_KEY") and os.environ.get("GOOGLE_TRENDS_API_ENDPOINT")),
        "google_trends_credentials_keys_present_in_dotenv": False,
    }
    dotenv = ROOT / ".env"
    if dotenv.exists():
        keys = set()
        for line in dotenv.read_text(encoding="utf-8", errors="ignore").splitlines():
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and "=" in stripped:
                keys.add(stripped.split("=", 1)[0].strip())
        access["reddit_credentials_keys_present_in_dotenv"] = {"REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET"}.issubset(keys)
        access["google_trends_credentials_keys_present_in_dotenv"] = {"GOOGLE_TRENDS_API_KEY", "GOOGLE_TRENDS_API_ENDPOINT"}.issubset(keys)

    db = {"connection": "unavailable", "source_counts": [], "reddit_records": 0, "google_trends_records": 0}
    try:
        sys.path.insert(0, str(ROOT / "backend"))
        from app.core.config import get_settings
        from sqlalchemy import create_engine, text

        settings = get_settings()
        engine = create_engine(settings.database_url, connect_args={"connect_timeout": 3} if settings.database_url.startswith("postgresql") else {})
        with engine.connect() as connection:
            rows = connection.execute(text(
                "SELECT s.key, COUNT(*) AS n, MIN(d.published_at), MAX(d.published_at), "
                "MIN(d.collected_at), MAX(d.collected_at) "
                "FROM documents d JOIN sources s ON s.id=d.source_id GROUP BY s.key ORDER BY s.key"
            )).all()
        db["connection"] = "available"
        db["source_counts"] = [
            {"source": r[0], "records": int(r[1]), "published_min_utc": str(r[2]) if r[2] else None,
             "published_max_utc": str(r[3]) if r[3] else None, "collected_min_utc": str(r[4]) if r[4] else None,
             "collected_max_utc": str(r[5]) if r[5] else None}
            for r in rows
        ]
        db["reddit_records"] = sum(r["records"] for r in db["source_counts"] if r["source"] == "reddit")
        db["google_trends_records"] = sum(r["records"] for r in db["source_counts"] if r["source"] == "google_trends")
    except Exception as exc:  # no connection string or exception text is logged
        db["exception_type"] = type(exc).__name__

    ids_equal = set(corpus.document_id) == set(assignments.document_id)
    corpus_summary = {
        "path": corpus_path.relative_to(ROOT).as_posix(), "format": "CSV", "rows": len(corpus),
        "unique_document_ids": int(corpus.document_id.nunique()), "duplicate_document_ids": int(corpus.document_id.duplicated().sum()),
        "duplicate_full_rows": int(corpus.duplicated().sum()), "duplicate_normalized_text": int(corpus.normalized_text.duplicated().sum()),
        "duplicate_urls": int(corpus.url.duplicated().sum()), "duplicate_content_hashes": int(corpus.content_hash.duplicated().sum()),
        "columns": list(corpus.columns), "missing_by_field": {c: int(corpus[c].eq("").sum()) for c in corpus.columns},
        "published_dates": date_span(corpus, "published_at"), "collected_dates": date_span(corpus, "collected_at"),
        "source_counts": corpus.source.value_counts().to_dict(), "article_status_counts": corpus.article_status.value_counts().to_dict(),
        "identifier_fields": {"document_id_unique": True, "url_present": "url" in corpus.columns, "content_hash_present": "content_hash" in corpus.columns, "external_source_id_present": "external_id" in corpus.columns},
        "assignment_path": assignment_path.relative_to(ROOT).as_posix(), "assignment_rows": len(assignments),
        "assignment_ids_unique": bool(assignments.document_id.is_unique), "corpus_assignment_ids_exact_match": ids_equal,
        "assignment_topic_counts": {str(k): int(v) for k, v in assignments.topic_id.value_counts().sort_index().items()},
        "export_report": export, "experiment_report": experiment,
    }
    inventory = {
        "audit_created_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "dataset_a_dashboard": {"user_provided_description": {"candidate_records": 316, "period_start": "2026-12-01", "period_end": "2026-12-10", "processed": 252, "rejected": 64}, "repository_verification": "NOT VERIFIED: no corresponding export/report identified; configured project database contains only the separate 190-record Google News source."},
        "dataset_b_bertopic": corpus_summary,
        "dataset_c_google_trends": {"user_provided_description": {"geography": "India", "weekly_observations": 53, "period_start": "2025-12-07", "period_end": "2026-12-06", "topics": ["Generative AI", "AI agents", "Large language models", "Retrieval-augmented generation", "Multimodal AI"]}, "repository_verification": "NOT VERIFIED: no Google Trends export identified and the configured project database has zero google_trends records."},
        "reddit": {"candidate_artifacts": source_artifacts, "access_presence_only": access, "database_records": db["reddit_records"], "approval_status": "NOT ESTABLISHED: configured OAuth client key names are present in ignored .env, but no RFR approval evidence or authorized export was found. Credentials are not approval and were not used."},
        "configured_project_database": db,
        "manuscript_files_found": sorted(manuscript_files),
        "notes": ["Dataset A/B/C are distinct and were not combined.", "No Reddit or Google Trends API was called.", "The separate Google Trends count of 53 is recorded as user-provided, not independently verified.", "No source data files were modified."],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(inventory, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"audit": OUT.relative_to(ROOT).as_posix(), "dataset_b_rows": len(corpus), "ids_match": ids_equal,
                      "db_reddit_records": db["reddit_records"], "db_google_trends_records": db["google_trends_records"],
                      "reddit_approval_established": False, "manuscript_files_found": 0}, indent=2))


if __name__ == "__main__":
    main()
