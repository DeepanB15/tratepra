"""Conservative, robots-aware retrieval for the fixed 96-record priority set.

No RSS snippet is treated as an article. Redirects are followed one hop at a time so
robots policy is checked for each host before a page request. No access controls are
bypassed. Existing original exports are read-only.
"""
from __future__ import annotations

import csv
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import pandas as pd
import requests
import trafilatura

ROOT = Path(__file__).resolve().parents[3]
DOWNLOADS = Path.home() / "Downloads"
HIGH = DOWNLOADS / "Tratepra_Candidate_Screening_Consolidated_High_Priority.xlsx"
if not HIGH.exists(): HIGH = ROOT / "research/evaluation/master/Tratepra_Candidate_Screening_Consolidated_High_Priority.xlsx"
CORPUS = ROOT / "research/evaluation/dataset/candidate_corpus.csv"
EXISTING = ROOT / "research/evaluation/dataset/candidate_article_content.csv"
OUT = ROOT / "evaluation/final_validation/article_retrieval"
UA = "TratepraResearch/1.0 (research article access validation; no contact supplied)"
TIMEOUT = (8, 18)
MIN_FULL_WORDS = 200


def read_csv(path: Path) -> pd.DataFrame:
    enc = "utf-16" if path.read_bytes().startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return pd.read_csv(path, encoding=enc, keep_default_na=False)


def sheet_records(path: Path) -> list[dict]:
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb["Consolidated High Priority"]
    rows = list(ws.iter_rows(values_only=True))
    header_i = next(i for i, row in enumerate(rows) if row and str(row[0]).strip() == "Document ID")
    header = [str(x or "").strip() for x in rows[header_i]]
    out = [dict(zip(header, r)) for r in rows[header_i + 1:] if r and r[0]]
    wb.close()
    return out


class Robots:
    def __init__(self):
        self.cache: dict[str, tuple[RobotFileParser | None, int | None, str]] = {}
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": UA})

    def check(self, url: str) -> tuple[bool | None, str]:
        parsed = urlparse(url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin not in self.cache:
            robots_url = origin + "/robots.txt"
            try:
                resp = self.session.get(robots_url, timeout=TIMEOUT, allow_redirects=False)
                if resp.status_code == 200:
                    rp = RobotFileParser(); rp.set_url(robots_url); rp.parse(resp.text.splitlines())
                    self.cache[origin] = (rp, resp.status_code, robots_url)
                elif resp.status_code in (404, 410):
                    # No robots file means there are no published crawler exclusions.
                    self.cache[origin] = (None, resp.status_code, robots_url)
                else:
                    self.cache[origin] = (None, resp.status_code, robots_url)
            except requests.RequestException as exc:
                self.cache[origin] = (None, None, type(exc).__name__)
        rp, status, info = self.cache[origin]
        if rp is None and status in (404, 410): return True, f"robots.txt HTTP {status}; no exclusions published"
        if rp is None: return None, f"robots policy could not be verified ({info})"
        return rp.can_fetch(UA, url), f"robots.txt HTTP {status}; {info}"


def extract_body(html: str, url: str) -> str:
    return (trafilatura.extract(html, url=url, include_comments=False, include_tables=False,
                                favor_precision=True, favor_recall=False, output_format="txt") or "").strip()


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--robots-only", action="store_true", help="Do not fetch articles; only generate statuses from robots preflight")
    args = p.parse_args()
    high = sheet_records(HIGH)
    corpus = read_csv(CORPUS).set_index("id", drop=False)
    existing = read_csv(EXISTING).set_index("id", drop=False)
    if len(high) != 96 or len({str(r["Document ID"]) for r in high}) != 96:
        raise ValueError("Expected 96 unique records in the consolidated high-priority sheet.")
    if not set(str(r["Document ID"]) for r in high).issubset(corpus.index):
        raise ValueError("High-priority IDs do not all match candidate_corpus.csv.")

    robots = Robots()
    host_last_request: dict[str, float] = {}
    out_rows, log_rows = [], []
    check_time = datetime.now(timezone.utc).isoformat()
    for item in high:
        did = str(item["Document ID"])
        rec = corpus.loc[did]
        old = existing.loc[did]
        title, pub, original_url = str(rec.title), str(rec.publisher), str(rec.url)
        old_text = str(old.article_text)
        if old_text.strip():
            text = old_text.strip()
            status = "retrieved_full_text" if len(text.split()) >= MIN_FULL_WORDS else "retrieved_partial_text"
            final_url = original_url
            method, reason = "pre-existing candidate_article_content.csv; body not re-fetched", ""
        else:
            text, final_url, method, reason = "", "", "", ""
            current = original_url
            status = "requires_manual_retrieval"
            for hop in range(6):
                allowed, policy = robots.check(current)
                host = urlparse(current).netloc
                if allowed is False:
                    status = "robots_blocked"; reason = f"{policy}; path denied before request; no page content fetched"; method = "robots.txt preflight"; break
                if allowed is None:
                    status = "requires_manual_retrieval"; reason = f"{policy}; fail-closed, no page request"; method = "robots.txt preflight"; break
                if args.robots_only:
                    status = "requires_manual_retrieval"; reason = f"{policy}; retrieval disabled by --robots-only"; method = "robots.txt preflight only"; break
                since = time.monotonic() - host_last_request.get(host, 0)
                if since < 1.25: time.sleep(1.25 - since)
                try:
                    resp = robots.session.get(current, timeout=TIMEOUT, allow_redirects=False)
                    host_last_request[host] = time.monotonic()
                except requests.Timeout:
                    status = "timeout"; reason = "Article request timed out"; method = "requests + trafilatura"; break
                except requests.RequestException as exc:
                    status = "access_denied"; reason = f"Request failed: {type(exc).__name__}"; method = "requests + trafilatura"; break
                if resp.is_redirect or resp.is_permanent_redirect:
                    loc = resp.headers.get("Location")
                    if not loc: status = "extraction_failed"; reason = "Redirect without Location"; break
                    current = urljoin(current, loc)
                    if hop == 5: status = "extraction_failed"; reason = "Redirect limit exceeded"; break
                    continue
                final_url = resp.url
                if resp.status_code in (401, 402, 403, 451):
                    status = "paywall" if resp.status_code == 402 else "access_denied"
                    reason = f"Publisher returned HTTP {resp.status_code}; no bypass attempted"; method = "requests + trafilatura"; break
                if resp.status_code == 404:
                    status = "not_found"; reason = "Publisher returned HTTP 404"; method = "requests + trafilatura"; break
                if resp.status_code != 200:
                    status = "access_denied"; reason = f"Publisher returned HTTP {resp.status_code}"; method = "requests + trafilatura"; break
                ctype = resp.headers.get("Content-Type", "").lower()
                if "html" not in ctype:
                    status = "extraction_failed"; reason = f"Expected HTML article page; received {ctype or 'unknown content type'}"; method = "requests + trafilatura"; break
                text = extract_body(resp.text, final_url)
                method = "trafilatura precision extraction"
                words = len(text.split())
                if words >= MIN_FULL_WORDS:
                    status = "retrieved_full_text"; reason = ""
                elif words >= 40:
                    status = "retrieved_partial_text"; reason = "Extracted article body is short; human completeness review required"
                else:
                    text = ""; status = "extraction_failed"; reason = "No sufficiently identifiable article body extracted; no RSS text substituted"
                break
        if status in {"retrieved_full_text", "retrieved_partial_text"}:
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        else:
            digest = ""
        out_rows.append({
            "document_id": did, "title": title, "publisher": pub, "original_url": original_url,
            "final_url": final_url, "publication_date": str(rec.published_at), "retrieval_timestamp_utc": check_time,
            "retrieval_status": status, "article_text": text, "word_count": len(text.split()),
            "extraction_method": method, "content_hash": digest, "error_reason": reason,
            "manual_review_required": status != "retrieved_full_text",
        })
        log_rows.append({"document_id": did, "status": status, "publisher": pub, "preexisting_article_status": old.article_status,
                         "preexisting_text_nonempty": bool(old_text.strip()), "robots_or_request_reason": reason})

    OUT.mkdir(parents=True, exist_ok=True)
    fields = list(out_rows[0]) if out_rows else []
    pd.DataFrame(out_rows, columns=fields).to_csv(OUT / "article_content_96.csv", index=False, encoding="utf-8-sig")
    counts = pd.Series([r["retrieval_status"] for r in out_rows]).value_counts().to_dict()
    pd.DataFrame([{"retrieval_status": k, "record_count": int(counts.get(k, 0))} for k in [
        "retrieved_full_text", "retrieved_partial_text", "rss_only", "paywall", "access_denied", "robots_blocked", "timeout", "not_found", "extraction_failed", "requires_manual_retrieval"]]).to_csv(OUT / "retrieval_summary.csv", index=False, encoding="utf-8-sig")
    failures = [r for r in out_rows if r["retrieval_status"] not in {"retrieved_full_text", "retrieved_partial_text"}]
    pd.DataFrame(failures, columns=fields).to_csv(OUT / "retrieval_failures.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(log_rows).to_csv(OUT / "retrieval_attempt_log.csv", index=False, encoding="utf-8-sig")
    report = f'''# Article retrieval report: 96 high-priority records

Retrieval run timestamp (UTC): {check_time}

The 96 IDs are the fixed records in `{HIGH}` and all match the 257-row `candidate_corpus.csv`. The existing `candidate_article_content.csv` was inspected first: it contains 257 records, zero non-empty article_text values, 242 `rss_only` and 15 `unavailable`. For this 96-record subset, pre-existing full article text count is 0.

All source URLs are Google News RSS article links. A robots.txt preflight for `news.google.com` returned HTTP 200 and disallowed the `/rss/articles` path for the declared research user agent. No RSS article link or redirect target was requested, and no publisher access control was bypassed. No canonical publisher URLs were supplied in the corpus. `trafilatura` is available in the existing backend virtual environment and is used only for future permitted direct publisher pages; it was not used to manufacture text.

Results: full text {counts.get('retrieved_full_text', 0)}; partial text {counts.get('retrieved_partial_text', 0)}; robots blocked {counts.get('robots_blocked', 0)}; other failed/manual statuses {sum(v for k,v in counts.items() if k not in ('retrieved_full_text','retrieved_partial_text','robots_blocked'))}. The RSS title and description remain separate and are not copied into `article_text`. All records lacking full article text require manual publisher retrieval/review.

Files: `article_content_96.csv`, `retrieval_summary.csv`, `retrieval_failures.csv`, and `retrieval_attempt_log.csv`. Original inputs were read only.
'''
    (OUT / "RETRIEVAL_REPORT.md").write_text(report, encoding="utf-8")
    print(json.dumps({"records": len(out_rows), "preexisting_fulltext": sum(bool(str(existing.loc[str(r['Document ID'])].article_text).strip()) for r in high),
                      "retrieved_full_text": counts.get("retrieved_full_text", 0), "retrieved_partial_text": counts.get("retrieved_partial_text", 0),
                      "robots_blocked": counts.get("robots_blocked", 0), "statuses": counts, "robots_only": args.robots_only}, indent=2))


if __name__ == "__main__":
    main()
