"""Minimise an already-obtained Reddit for Researchers export.

This is an offline importer, not a collector. It refuses to run without an explicit
approval assertion and a local approval record; it never connects to Reddit.
Keep the original authorised export under data/raw and store cleaned data separately.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ALLOWED_SUBREDDITS = {"MachineLearning", "LocalLLaMA", "artificial", "LanguageTechnology", "OpenAI"}
START = datetime(2025, 12, 7, tzinfo=timezone.utc)
END_EXCLUSIVE = datetime(2026, 12, 7, tzinfo=timezone.utc)


def get(row: dict, *keys: str) -> str:
    for key in keys:
        val = row.get(key)
        if val not in (None, ""):
            return str(val)
    return ""


def utc_time(value: str) -> datetime | None:
    if not value:
        return None
    try:
        if value.replace(".", "", 1).isdigit():
            return datetime.fromtimestamp(float(value), timezone.utc)
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed.astimezone(timezone.utc)
    except (ValueError, OverflowError, OSError):
        return None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="RFR export located under evaluation/multisource/data/raw/")
    parser.add_argument("--approval-record", required=True, help="Local proof of RFR approval; contents are not read or logged")
    parser.add_argument("--approved-by-reddit", action="store_true", help="Explicitly attest that this project/export is covered by RFR approval")
    args = parser.parse_args()
    src = Path(args.input).resolve()
    raw_root = (ROOT / "evaluation/multisource/data/raw").resolve()
    approval = Path(args.approval_record).resolve()
    if not args.approved_by_reddit or not os.environ.get("REDDIT_RFR_ACCESS_APPROVED", "").lower() == "true":
        parser.error("Refusing to process Reddit data: require --approved-by-reddit and REDDIT_RFR_ACCESS_APPROVED=true after approval is granted.")
    if not approval.is_file():
        parser.error("Refusing to process Reddit data: approval record file is missing.")
    if raw_root not in src.parents or not src.is_file():
        parser.error("Input must be an existing authorised export stored under evaluation/multisource/data/raw/.")
    if src.suffix.lower() == ".csv":
        with src.open(newline="", encoding="utf-8-sig") as handle:
            records = list(csv.DictReader(handle))
    elif src.suffix.lower() == ".json":
        payload = json.loads(src.read_text(encoding="utf-8"))
        records = payload if isinstance(payload, list) else payload.get("data", payload.get("posts", []))
    else:
        parser.error("Supported authorised export formats are CSV or JSON.")

    now = datetime.now(timezone.utc).isoformat()
    cleaned, exclusions = [], {"deleted_or_removed": 0, "missing_id": 0, "missing_or_invalid_timestamp": 0,
                              "outside_prespecified_period": 0, "outside_prespecified_communities": 0, "missing_text": 0}
    for row in records:
        status = get(row, "data_availability", "status").lower()
        if status in {"deleted", "removed", "unavailable", "tombstone"} or row.get("is_deleted") is True or row.get("is_removed") is True:
            exclusions["deleted_or_removed"] += 1
            continue
        post_id = get(row, "post_id", "id")
        if not post_id:
            exclusions["missing_id"] += 1
            continue
        created = utc_time(get(row, "created_utc", "created_at", "created"))
        if created is None:
            exclusions["missing_or_invalid_timestamp"] += 1
            continue
        if not START <= created < END_EXCLUSIVE:
            exclusions["outside_prespecified_period"] += 1
            continue
        subreddit = get(row, "subreddit").removeprefix("r/")
        if subreddit not in ALLOWED_SUBREDDITS:
            exclusions["outside_prespecified_communities"] += 1
            continue
        title, body = get(row, "title"), get(row, "selftext", "body", "text")
        if not (title.strip() or body.strip()):
            exclusions["missing_text"] += 1
            continue
        retrieved = get(row, "retrieved_at_utc", "retrieved_at")
        cleaned.append({
            "post_id": post_id, "subreddit": subreddit, "title": title, "selftext": body,
            "created_at_utc": created.isoformat(), "score": get(row, "score", "upvotes"),
            "comment_count": get(row, "comment_count", "num_comments"), "permalink": get(row, "permalink", "url"),
            "retrieved_at_utc": retrieved, "imported_at_utc": now,
            "data_availability": status or "available", "topic_category": "",
        })
    ids = [r["post_id"] for r in cleaned]
    duplicate_ids = len(ids) - len(set(ids))
    if duplicate_ids:
        seen, unique = set(), []
        for row in cleaned:
            if row["post_id"] not in seen:
                unique.append(row)
                seen.add(row["post_id"])
        cleaned = unique

    dest = ROOT / "evaluation/multisource/data/processed/reddit_posts_minimised.csv"
    dest.parent.mkdir(parents=True, exist_ok=True)
    fields = list(cleaned[0]) if cleaned else ["post_id", "subreddit", "title", "selftext", "created_at_utc", "score", "comment_count", "permalink", "retrieved_at_utc", "imported_at_utc", "data_availability", "topic_category"]
    with dest.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(cleaned)
    summary = {"source_format": src.suffix.lower(), "raw_export_rows": len(records), "cleaned_eligible_records": len(cleaned),
               "duplicate_ids_removed": duplicate_ids, "exclusions": exclusions,
               "records_by_subreddit": {s: sum(r["subreddit"] == s for r in cleaned) for s in sorted(ALLOWED_SUBREDDITS)},
               "collection_period_utc": {"start_inclusive": START.isoformat(), "end_exclusive": END_EXCLUSIVE.isoformat()},
               "approval_record_checked": True, "approval_record_contents_logged": False,
               "cleaned_output": dest.relative_to(ROOT).as_posix(), "topic_labels_assigned": False}
    (ROOT / "evaluation/multisource/outputs/reddit_collection_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"rows_read": len(records), "eligible_rows": len(cleaned), "duplicates_removed": duplicate_ids, "output": summary["cleaned_output"]}))


if __name__ == "__main__":
    main()
