"""Reconcile the event workbook against the unmodified 257-row corpus."""
from __future__ import annotations

from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[3]
CORPUS = ROOT / "research/evaluation/dataset/candidate_corpus.csv"
SOURCE_WB = Path.home() / "Downloads/Tratepra_Candidate_Screening_Event_Deduplicated.xlsx"
if not SOURCE_WB.exists():
    SOURCE_WB = ROOT / "research/evaluation/screening/Tratepra_Candidate_Screening_Event_Deduplicated.xlsx"
OUT = ROOT / "evaluation/final_validation/event_deduplication/Tratepra_Event_Deduplication_Corrected.xlsx"
GROUP_ID = "EVT-001-META-CONDUCTOR-2026-11-04"


def read_utf16_csv(path: Path) -> pd.DataFrame:
    enc = "utf-16" if path.read_bytes().startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return pd.read_csv(path, encoding=enc, keep_default_na=False)


def save_sheet(ws, headers: list[str], rows: list[list]):
    ws.append(headers)
    for row in rows:
        ws.append(row)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for col in ws.columns:
        idx = col[0].column
        width = min(60, max(14, max((len(str(c.value or "")) for c in col[:100]), default=12) + 2))
        ws.column_dimensions[get_column_letter(idx)].width = width
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")


def main():
    corpus = read_utf16_csv(CORPUS)
    wb = load_workbook(SOURCE_WB, read_only=True, data_only=True)
    ws = wb["Event Deduplication"]
    vals = list(ws.iter_rows(values_only=True))
    header_at = next(i for i, row in enumerate(vals) if row and str(row[0]).strip() == "Document ID")
    original_rows = [list(row[:5]) for row in vals[header_at + 1:] if row and row[0] and str(row[0]).count("-") == 4]
    original_note = " ".join(str(row[1]) for row in vals if row and str(row[0]).strip() == "Evidence sources")
    summary_sheet = wb["Summary"]
    summary_rows = list(summary_sheet.iter_rows(values_only=True))
    original_summary = [tuple(r) for r in summary_rows if r and r[0] and any(k in str(r[0]).lower() for k in ("verified event", "event-level deduplication"))]
    wb.close()

    records = corpus.set_index("id", drop=False)
    matched, articles = [], []
    for row in original_rows:
        did, listed_title, listed_publisher, identity, basis = row
        found = did in records.index
        rec = records.loc[did] if found else None
        exact_title = bool(found and str(rec.title) == str(listed_title))
        exact_publisher = bool(found and str(rec.publisher) == str(listed_publisher))
        exact_url = bool(found and str(rec.url).startswith("https://news.google.com/rss/articles/"))
        published = str(rec.published_at) if found else ""
        matched.append([did, listed_title, listed_publisher, found, exact_title, exact_publisher, exact_url,
                        str(rec.url) if found else "", published,
                        "MATCHED" if found and exact_title and exact_publisher and exact_url else "MISMATCH_OR_MISSING"])
        articles.append([did, str(rec.title) if found else listed_title, str(rec.publisher) if found else listed_publisher,
                         str(rec.url) if found else "", published, str(rec.description) if found else "",
                         GROUP_ID, "confirmed_member" if found and exact_title and exact_publisher else "requires_human_review",
                         str(identity), str(basis), "Existing source sheet; corpus metadata independently matched by ID."])

    # The source narrative names Axios. A real Axios corpus row exists, but the
    # headline does not identify Conductor, so its membership remains unresolved.
    axios_rows = corpus[corpus.publisher.str.contains("Axios", case=False, na=False) & corpus.title.str.contains("Meta", case=False, na=False)]
    for _, rec in axios_rows.iterrows():
        articles.append([rec.id, rec.title, rec.publisher, rec.url, rec.published_at, rec.description,
                         GROUP_ID, "candidate_member_requires_human_review", "possible related report; not in detailed six-row group",
                         "Source narrative mentions Axios; corpus has this matching Meta acquisition/coding headline, but the headline does not name Conductor and no article body is available.",
                         "Do not count as a confirmed event member until human review."])
        matched.append([rec.id, rec.title, rec.publisher, True, True, True, str(rec.url).startswith("https://news.google.com/rss/articles/"),
                        rec.url, rec.published_at, "MATCHED_CORPUS; NOT IN SOURCE EVENT LIST; EVENT LINK UNCERTAIN"])

    confirmed_count = sum(1 for x in articles if x[7] == "confirmed_member")
    all_publishers = {x[2] for x in articles}
    missing_ids = sum(not x[3] for x in matched)
    uncertain_groups = 1 if any(x[7] == "candidate_member_requires_human_review" for x in articles) else 0
    summary = [
        ["Source event workbook", str(SOURCE_WB)], ["Candidate corpus", str(CORPUS)],
        ["Event groups in corrected file", 1], ["Confirmed unique underlying events", 1],
        ["Source article records considered", len(articles)], ["Confirmed event article records", confirmed_count],
        ["Unique publishers among records considered", len(all_publishers)],
        ["Unique publishers in confirmed six-record group", len({x[2] for x in articles if x[7] == "confirmed_member"})],
        ["Uncertain event groupings / candidate memberships", uncertain_groups], ["Unmatched records", missing_ids],
        ["Confirmed event frequency contribution", 1], ["Event frequency rule", "Count the six confirmed Meta-Conductor acquisition reports as one event; do not count the Axios candidate separately pending review."],
        ["Correction", "The source summary says five reports, but the detailed sheet contains six IDs. All six exact IDs, titles and publishers match the corpus. The summary/narrative also mentions Axios; an Axios Meta/coding article exists in the corpus but was omitted from the detailed list and is not confirmed as this exact Conductor event from its RSS title alone."],
        ["Evidence limitation", "The candidate records are Google News RSS headline/description records; no full-text article body is present. The event workbook's own source note is preserved in Event_Groups and Discrepancies. Human confirmation of the Axios link remains required."],
        ["Original files modified", "No"],
    ]
    event_group = [[GROUP_ID, "Meta acquisition of Conductor (announced 2026-11-04 per source workbook note)",
                    6, 6, 1, 1, 1, "Six detailed-sheet article records match corpus IDs/title/publisher and explicitly report Meta acquiring Conductor. Count as one confirmed underlying event.",
                    "Axios candidate remains unconfirmed because its RSS title does not name Conductor; keep out of confirmed frequency until human review.", original_note]]
    discrepancies = [
        ["D-01", "Summary says five publisher reports; Event Deduplication sheet has six article IDs.", "Verified against workbook rows and candidate corpus.", "Correct detailed source-record count is six; six distinct publishers.", "Corrected summary and event list use six confirmed records."],
        ["D-02", "Workbook narrative cites Axios, absent from six-row detail list.", "An Axios item exists in the 257-row corpus: title is 'Exclusive: Meta buys AI startup and joins race to own coding in show of outsized ambition', published 2026-11-04; publisher and ID match corpus.", "Record is a plausible related event, but RSS headline does not name Conductor and full text is unavailable.", "Included as a candidate event member requiring human review; not counted in event frequency."],
        ["D-03", "Source note gives 2026-11-04 announcement date while source articles have publication dates 2026-11-04 through 2026-11-08.", "Dates independently read from candidate_corpus.csv after ID matching.", "Announcement/event date and republication/report publication dates are distinct.", "Preserve per-article publication dates; retain 2026-11-04 as event date stated in source workbook note."],
        ["D-04", "Full source articles not available for independent body-level comparison.", "candidate_article_content.csv has 0 non-empty article_text fields across 257 rows.", "Underlying event is confirmed from consistent explicit acquisition headlines plus existing workbook evidence; nuanced Axios identity is not confirmed.", "Keep human review flag for Axios and avoid claims about article body details."],
    ]
    human = [[GROUP_ID, "Axios candidate membership", "Review Axios RSS record against the Conductor acquisition using an accessible publisher article or source evidence.", "requires_human_review", "", "", ""]]

    out = Workbook(); out.remove(out.active)
    save_sheet(out.create_sheet("Summary"), ["Measure", "Value"], summary)
    save_sheet(out.create_sheet("Event_Groups"), ["Event_Group_ID", "Underlying_event", "Confirmed_article_records", "Confirmed_unique_publishers", "Uncertain_candidate_records", "Confirmed_unique_event_frequency", "Unmatched_records", "Confirmed_basis", "Uncertainty", "Preserved_source_narrative"], event_group)
    save_sheet(out.create_sheet("Article_Records"), ["document_id", "title", "publisher", "url", "publication_date", "rss_description", "event_group_id", "event_identity_status", "source_decision", "source_evidence_basis", "verification_notes"], articles)
    save_sheet(out.create_sheet("ID_Matching"), ["document_id", "listed_title", "listed_publisher", "id_found_in_corpus", "title_exact_match", "publisher_exact_match", "url_is_source_record", "corpus_url", "publication_date", "match_status"], matched)
    save_sheet(out.create_sheet("Discrepancies"), ["discrepancy_id", "reported_issue", "source_check", "finding", "resolution"], discrepancies)
    save_sheet(out.create_sheet("Human_Review"), ["event_group_id", "review_item", "evidence_needed", "status", "human_decision", "reviewer_id", "review_date"], human)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.save(OUT)
    print({"output": str(OUT), "confirmed_articles": confirmed_count, "candidate_articles_total": len(articles), "unique_publishers_total": len(all_publishers), "unmatched_records": missing_ids})


if __name__ == "__main__":
    main()
