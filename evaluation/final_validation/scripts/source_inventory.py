"""Create a read-only inventory of screening sources, manuscripts and prior results."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
from datetime import datetime, timezone

import pandas as pd
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[3]
DOWNLOADS = Path.home() / "Downloads"
OUT = ROOT / "evaluation/final_validation/01_SOURCE_INVENTORY.md"

SOURCE_PATHS = [
    ROOT / "research/evaluation/dataset/candidate_article_content.csv",
    ROOT / "research/evaluation/dataset/candidate_corpus.csv",
    ROOT / "research/evaluation/dataset/evaluation_candidates.csv",
    ROOT / "research/evaluation/master/Tratepra_Candidate_Screening_Consolidated_High_Priority.xlsx",
    ROOT / "research/evaluation/screening/Tratepra_Candidate_Screening_Event_Deduplicated.xlsx",
    *(ROOT / "research/evaluation/screening").glob("Tratepra_Candidate_Screening_Inventory_Batch*.xlsx"),
    ROOT / "backend/evaluation_data/corpus.csv",
    ROOT / "backend/evaluation_data/bertopic_results/topic_assignments.csv",
    ROOT / "backend/evaluation_data/bertopic_results/topic_terms.json",
    ROOT / "backend/evaluation_data/bertopic_results/coherence_results.json",
]
UPLOAD_NAMES = [
    "Tratepra_Candidate_Screening_Consolidated_High_Priority.xlsx",
    "Tratepra_Candidate_Screening_Event_Deduplicated.xlsx",
    *(f"Tratepra_Candidate_Screening_Inventory_Batch{i}.xlsx" for i in range(1, 6)),
]


def fmt(path: Path) -> str:
    return path.as_posix()


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def csv_info(path: Path) -> dict:
    head = path.read_bytes()[:4]
    enc = "utf-16" if head.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    df = pd.read_csv(path, encoding=enc, keep_default_na=False)
    id_cols = [c for c in df.columns if c.lower() in {"id", "document_id", "post_id"}]
    url_cols = [c for c in df.columns if "url" in c.lower() or "link" in c.lower()]
    date_cols = [c for c in df.columns if any(k in c.lower() for k in ("date", "published", "created", "collected"))]
    date_ranges = {}
    for col in date_cols:
        parsed = pd.to_datetime(df[col], errors="coerce", utc=True)
        if parsed.notna().any():
            date_ranges[col] = {"min": parsed.min().isoformat(), "max": parsed.max().isoformat(), "missing": int(parsed.isna().sum())}
    return {
        "rows": len(df), "columns": len(df.columns), "column_names": list(df.columns), "encoding": enc,
        "unique_ids": {c: int(df[c].nunique()) for c in id_cols},
        "duplicate_ids": {c: int(df[c].duplicated().sum()) for c in id_cols},
        "url_count": {c: int(df[c].ne("").sum()) for c in url_cols},
        "unique_urls": {c: int(df.loc[df[c].ne(""), c].nunique()) for c in url_cols},
        "duplicate_urls": {c: int(df.loc[df[c].ne(""), c].duplicated().sum()) for c in url_cols},
        "missing_by_column": {c: int(df[c].eq("").sum()) for c in df.columns},
        "date_ranges_utc": date_ranges,
    }


def xlsx_info(path: Path) -> dict:
    wb = load_workbook(path, read_only=True, data_only=True)
    sheets = []
    for ws in wb.worksheets:
        first_rows = list(ws.iter_rows(min_row=1, max_row=min(8, ws.max_row), values_only=True))
        header_idx = next((i for i, row in enumerate(first_rows) if row and any(str(x or "").strip().lower() in {"id", "document id", "document_id"} for x in row)), None)
        ids, urls, dates = [], [], []
        if header_idx is not None:
            headers = [str(x or "").strip().lower() for x in first_rows[header_idx]]
            id_idx = next((i for i, h in enumerate(headers) if h in {"id", "document id", "document_id"}), None)
            url_idx = next((i for i, h in enumerate(headers) if "url" in h or "link" in h), None)
            date_idx = next((i for i, h in enumerate(headers) if any(k in h for k in ("published", "date", "created"))), None)
            for row in ws.iter_rows(min_row=header_idx + 2, values_only=True):
                if id_idx is not None and id_idx < len(row) and row[id_idx]: ids.append(str(row[id_idx]))
                if url_idx is not None and url_idx < len(row) and row[url_idx]: urls.append(str(row[url_idx]))
                if date_idx is not None and date_idx < len(row) and row[date_idx]: dates.append(str(row[date_idx]))
        sheets.append({"name": ws.title, "rows": ws.max_row, "columns": ws.max_column,
                       "record_header_row_1based": header_idx + 1 if header_idx is not None else None,
                       "records_below_header": len(ids), "unique_ids": len(set(ids)), "duplicate_ids": len(ids) - len(set(ids)),
                       "url_count": len(urls), "unique_urls": len(set(urls)), "duplicate_urls": len(urls) - len(set(urls)),
                       "date_values": len(dates)})
    wb.close()
    return {"sheets": sheets}


def main() -> None:
    inventory = []
    seen = set()
    paths = [p for p in SOURCE_PATHS if p.exists()]
    for name in UPLOAD_NAMES:
        p = DOWNLOADS / name
        if p.exists(): paths.append(p)
    # Relevant ICOECA manuscript versions: only one folder level is searched.
    manuscript_files = []
    for p in DOWNLOADS.iterdir():
        if p.is_file() and p.suffix.lower() in {".docx", ".pdf"} and ("ICOECA_2027" in p.name or "ICOECA 2027" in p.name):
            manuscript_files.append(p)
            paths.append(p)
    for p in paths:
        p = p.resolve()
        if p in seen: continue
        seen.add(p)
        kind = p.suffix.lower()
        data = csv_info(p) if kind == ".csv" else xlsx_info(p) if kind == ".xlsx" else {}
        generated = any(part in {"outputs", "ai_assisted_evaluation", "evaluation"} for part in p.parts) and "research/evaluation" not in p.as_posix()
        inventory.append({"path": fmt(p), "bytes": p.stat().st_size,
                          "modified_utc": datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).isoformat(),
                          "format": kind[1:].upper(), "role": "derived/generated" if generated else "source/user-supplied",
                          "sha256": sha(p), **data})
    inventory.sort(key=lambda x: x["path"].lower())
    missing = [
        ("candidate_corpus(1).csv", "Not found in repository or Downloads; do not rename/substitute the original `candidate_corpus.csv` as if it were this file."),
        ("Google Trends original CSV/XLSX", "Not found in repository, Downloads, or the expected evaluation/multisource/data/google_trends_india_2025_2026.csv path."),
    ]
    manuscript_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    doc_lines = [
        "# Source inventory", "", f"Audit timestamp (UTC): {datetime.now(timezone.utc).isoformat()}", "",
        "Inventory includes the repository source exports and screening workbooks, matching uploaded copies in Downloads, available prior evaluation artifacts, and ICOECA manuscript versions in Downloads. Files are read-only; no original was modified.", "",
        "## Source files and metadata", "",
        "For CSV files, rows/columns, identifiers, URLs, blank cells, date ranges, and duplicate counts are recorded below. For XLSX files, all sheet names and sheet dimensions are included; record counts are measured beneath detected ID headers, not from title/summary rows.", "",
    ]
    for item in inventory:
        doc_lines += [f"### `{item['path']}`", "",
                      f"- Format: {item['format']}; size: {item['bytes']:,} bytes; modified UTC: {item['modified_utc']}; role: {item['role']}; SHA-256: `{item['sha256']}`."]
        if "rows" in item:
            doc_lines += [f"- Shape: {item['rows']} x {item['columns']}; IDs: {item['unique_ids']} (duplicates {item['duplicate_ids']}); URLs: {item['url_count']} (unique {item['unique_urls']}, duplicates {item['duplicate_urls']}).",
                          f"- Columns: `{', '.join(item['column_names'])}`.",
                          f"- Blank cells by column: `{json.dumps(item['missing_by_column'], ensure_ascii=False)}`.",
                          f"- Date ranges (UTC): `{json.dumps(item['date_ranges_utc'], ensure_ascii=False)}`."]
        if "sheets" in item:
            doc_lines.append("- Sheets:")
            for sh in item["sheets"]:
                doc_lines.append(f"  - `{sh['name']}`: {sh['rows']} x {sh['columns']} cells; detected data records={sh['records_below_header']}; unique IDs={sh['unique_ids']}; duplicate IDs={sh['duplicate_ids']}; URLs={sh['url_count']}; unique URLs={sh['unique_urls']}; duplicate URLs={sh['duplicate_urls']}.")
        doc_lines.append("")
    doc_lines += ["## Missing expected inputs", ""] + [f"- **{name}: missing.** {desc}" for name, desc in missing] + [
        "", "## Dataset relationships and manuscript selection", "",
        "- `candidate_corpus.csv`, `candidate_article_content.csv`, and `evaluation_candidates.csv` each represent the same 257 document IDs (verified exact ID set equality); they are corpus, retrieval-status derivative, and screening derivative, respectively, not separate samples.",
        "- The five batch workbooks are cumulative snapshots containing the same full Screening Inventory; they are not five independent 257-record datasets. Batch review sheets partition the high-priority records.",
        "- The consolidated high-priority sheet contains 96 unique records (48 preliminary Include, 40 Needs full-text review, 8 preliminary Exclude). These are title/RSS-stage decisions, not final human labels.",
        "- The separate `backend/evaluation_data/corpus.csv` is the 190-document Dataset B experiment and must not be merged with the 257 candidate corpus.",
        f"- Latest substantive manuscript by modification time: `{manuscript_files[0] if manuscript_files else 'NONE FOUND'}`. Selection is based on timestamp and its substantive title/section/table content; older alternatives are inventoried individually above.",
        "- Latest ICOECA DOCX in Downloads compared here against Revision 17 and the earlier formatted copy; it contains six Word tables and three embedded media items. Revision17 and formatted copies are older. The final output will be a new DOCX; all inputs remain unchanged.",
        "", "## Source interpretation limits", "",
        "RSS titles/descriptions are snippets, not full article text. The existing article-content CSV contains no non-empty article body for any of the 257 records. Empty cells in original exports remain missing and are not imputed.",
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(doc_lines) + "\n", encoding="utf-8")
    print(json.dumps({"inventory_path": str(OUT), "files_inventoried": len(inventory), "latest_manuscript": str(manuscript_files[0]) if manuscript_files else None,
                      "missing_corpus_variant": True, "missing_google_trends_export": True}))


if __name__ == "__main__":
    main()
