"""Validate a user-supplied Google Trends CSV without altering its values."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
TOPICS = ["Generative AI", "AI agents", "Large language models", "Retrieval-augmented generation", "Multimodal AI"]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--csv", required=True)
    p.add_argument("--metadata", required=True, help="Sidecar JSON recording geography, query text, and week-label semantics")
    args = p.parse_args()
    csv_path, meta_path = Path(args.csv).resolve(), Path(args.metadata).resolve()
    if not csv_path.is_file() or not meta_path.is_file():
        p.error("Both original export CSV and metadata sidecar must exist.")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    if meta.get("geography") != "India" or meta.get("week_label_semantics") != "week_start_utc":
        p.error("Metadata must confirm geography=India and week_label_semantics=week_start_utc; do not infer these from dates.")
    frame = pd.read_csv(csv_path, encoding="utf-8-sig")
    date_col = next((c for c in ("week_start", "Week", "week") if c in frame.columns), None)
    if date_col is None or any(topic not in frame.columns for topic in TOPICS):
        p.error("CSV must have a week_start/Week column and the exact five topic columns listed in the README.")
    dates = pd.to_datetime(frame[date_col], errors="coerce", utc=True)
    values = frame[TOPICS].apply(pd.to_numeric, errors="coerce")
    out = {
        "source_path": str(csv_path), "metadata_path": str(meta_path), "format": "CSV",
        "geography": meta["geography"], "week_label_semantics": meta["week_label_semantics"],
        "query_configuration": meta.get("queries"), "rows": len(frame), "columns": list(frame.columns),
        "date_column": date_col, "invalid_or_missing_dates": int(dates.isna().sum()),
        "date_min_utc": dates.min().isoformat() if dates.notna().any() else None,
        "date_max_utc": dates.max().isoformat() if dates.notna().any() else None,
        "duplicate_week_labels": int(dates[dates.notna()].duplicated().sum()),
        "value_missing_counts": {c: int(values[c].isna().sum()) for c in TOPICS},
        "values_outside_0_100": {c: int(((values[c] < 0) | (values[c] > 100)).sum()) for c in TOPICS},
        "values_are_relative_interest_not_absolute_search_counts": True,
        "original_values_modified": False,
    }
    dest = ROOT / "evaluation/multisource/outputs/google_trends_validation.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"rows": out["rows"], "date_min_utc": out["date_min_utc"], "date_max_utc": out["date_max_utc"], "output": dest.relative_to(ROOT).as_posix()}))


if __name__ == "__main__":
    main()
