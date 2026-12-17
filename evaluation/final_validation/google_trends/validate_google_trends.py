"""Validate, but never overwrite, the original five-topic Google Trends export."""
from __future__ import annotations

import csv
import json
from pathlib import Path
from datetime import datetime, timezone, timedelta
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "evaluation/multisource/data/google_trends_india_2025_2026.csv"
META = ROOT / "evaluation/multisource/data/google_trends_metadata.json"
OUT = ROOT / "evaluation/final_validation/google_trends"
TOPICS = ["Generative AI", "AI agents", "Large language models", "Retrieval-augmented generation", "Multimodal AI"]
START = pd.Timestamp("2025-12-07", tz="UTC")
END = pd.Timestamp("2026-12-06", tz="UTC")


def find_header(path: Path, encoding: str) -> int:
    with path.open("r", encoding=encoding, errors="replace", newline="") as f:
        for i, row in enumerate(csv.reader(f)):
            if not row: continue
            first = row[0].strip().lstrip("\ufeff").lower()
            if first in {"week", "date", "week_start", "week start"} and len(row) >= 6:
                normalized = [c.strip().split(": (India)")[0].strip() for c in row[1:]]
                if all(t in normalized for t in TOPICS): return i
    raise ValueError("Could not locate one header row containing a week/date column and all five exact topic columns.")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    if not INPUT.exists():
        report = {"status":"BLOCKED_MISSING_ORIGINAL_EXPORT", "input_path":str(INPUT), "metadata_path":str(META),
                  "observations":None, "date_min_utc":None, "date_max_utc":None, "topics_verified":[],
                  "missing_dates":None, "duplicate_dates":None, "missing_values":None, "score_range_checks":None,
                  "clean_derived_file":None,
                  "note":"No Trends observations generated. Supply the original official CSV and settings metadata sidecar; do not infer a 53-row count."}
        (OUT/"google_trends_validation.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
        (OUT/"google_trends_validation_report.md").write_text(f"# Google Trends validation\n\n**Status: BLOCKED - original export missing.** Expected input: `{INPUT}`. No values, observation count, date range, or weekly coverage were inferred. The prior 53-observation statement remains unverified. Follow `GOOGLE_TRENDS_EXPORT_INSTRUCTIONS.md`.\n",encoding="utf-8")
        print(json.dumps({"status":report["status"],"input":str(INPUT)})); return 0
    if not META.exists():
        metadata = {}
    else:
        metadata = json.loads(META.read_text(encoding="utf-8"))
    prefix = INPUT.read_bytes()[:4]
    encoding = "utf-16" if prefix.startswith((b"\xff\xfe",b"\xfe\xff")) else "utf-8-sig"
    header = find_header(INPUT, encoding)
    df = pd.read_csv(INPUT, encoding=encoding, skiprows=header, keep_default_na=False)
    date_col = df.columns[0]
    column_map = {str(c).strip().split(": (India)")[0].strip(): c for c in df.columns[1:]}
    missing_topics = [t for t in TOPICS if t not in column_map]
    dates = pd.to_datetime(df[date_col], errors="coerce", utc=True)
    values = pd.DataFrame({t:pd.to_numeric(df[column_map[t]], errors="coerce") for t in TOPICS if t in column_map})
    valid_dates = dates.dropna()
    unique_dates = sorted(set(valid_dates))
    expected = pd.date_range(START, END, freq="7D")
    absent_weeks = [d.isoformat() for d in expected if d not in set(unique_dates)]
    gaps = []
    for a,b in zip(unique_dates, unique_dates[1:]):
        if b-a != pd.Timedelta(days=7): gaps.append({"from":a.isoformat(),"to":b.isoformat(),"gap_days":(b-a).days})
    range_checks = {c:{"below_zero":int((values[c]<0).sum()),"above_100":int((values[c]>100).sum()),
                       "minimum":float(values[c].min()) if values[c].notna().any() else None,
                       "maximum":float(values[c].max()) if values[c].notna().any() else None} for c in values.columns}
    metadata_expected = {"geography":"India","date_start_inclusive":"2025-12-07","date_end_inclusive":"2026-12-06",
                         "frequency":"weekly","search_type":"Web Search","term_mode":"Search term","topics":TOPICS}
    metadata_checks = {k:{"expected":v,"actual":metadata.get(k),"matches":metadata.get(k)==v} for k,v in metadata_expected.items()}
    missing_values = {c:int(values[c].isna().sum()) for c in values.columns}
    clean = pd.DataFrame({"week_start_utc":dates})
    for t in TOPICS: clean[t] = values[t] if t in values else pd.NA
    clean = clean.sort_values("week_start_utc",kind="stable")
    clean_path = OUT/"google_trends_india_2025_2026_clean.csv"
    clean.to_csv(clean_path,index=False,encoding="utf-8-sig")
    verified = not missing_topics and not dates.isna().any() and not gaps and not absent_weeks and all(x["matches"] for x in metadata_checks.values()) and not any(v["below_zero"] or v["above_100"] for v in range_checks.values())
    result = {"status":"VALIDATED" if verified else "VALIDATION_WARNINGS", "input_path":str(INPUT),"metadata_path":str(META),
              "format":"CSV","encoding":encoding,"header_row_1based":header+1,"columns":list(df.columns),
              "observations":len(df),"valid_date_count":int(dates.notna().sum()),"invalid_or_missing_dates":int(dates.isna().sum()),
              "date_min_utc":valid_dates.min().isoformat() if len(valid_dates) else None,"date_max_utc":valid_dates.max().isoformat() if len(valid_dates) else None,
              "duplicate_date_rows":int(valid_dates.duplicated().sum()),"missing_expected_week_dates":absent_weeks,"gaps_between_observed_dates":gaps,
              "topics_found":[t for t in TOPICS if t in column_map],"topics_missing":missing_topics,
              "missing_values_by_topic":missing_values,"score_ranges":range_checks,"metadata_checks":metadata_checks,
              "relative_interest_not_absolute_search_counts":True,"original_input_modified":False,"clean_derived_file":str(clean_path)}
    (OUT/"google_trends_validation.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (OUT/"google_trends_validation_report.md").write_text("# Google Trends validation report\n\n"+"```json\n"+json.dumps(result,indent=2,ensure_ascii=False)+"\n```\n",encoding="utf-8")
    print(json.dumps({"status":result["status"],"observations":len(df),"date_min":result["date_min_utc"],"date_max":result["date_max_utc"],"missing_weeks":len(absent_weeks),"derived":str(clean_path)}))
    return 0


if __name__ == "__main__": raise SystemExit(main())
