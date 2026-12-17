# Article retrieval report: 96 high-priority records

Retrieval run timestamp (UTC): 2026-12-17T13:30:18.229678+00:00

The 96 IDs are the fixed records in `C:\Users\Deepan B\Downloads\Tratepra_Candidate_Screening_Consolidated_High_Priority.xlsx` and all match the 257-row `candidate_corpus.csv`. The existing `candidate_article_content.csv` was inspected first: it contains 257 records, zero non-empty article_text values, 242 `rss_only` and 15 `unavailable`. For this 96-record subset, pre-existing full article text count is 0.

All source URLs are Google News RSS article links. A robots.txt preflight for `news.google.com` returned HTTP 200 and disallowed the `/rss/articles` path for the declared research user agent. No RSS article link or redirect target was requested, and no publisher access control was bypassed. No canonical publisher URLs were supplied in the corpus. `trafilatura` is available in the existing backend virtual environment and is used only for future permitted direct publisher pages; it was not used to manufacture text.

Results: full text 0; partial text 0; robots blocked 96; other failed/manual statuses 0. The RSS title and description remain separate and are not copied into `article_text`. All records lacking full article text require manual publisher retrieval/review.

Files: `article_content_96.csv`, `retrieval_summary.csv`, `retrieval_failures.csv`, and `retrieval_attempt_log.csv`. Original inputs were read only.
