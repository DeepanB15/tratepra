# Multisource data quality and provenance audit

Audit generated from the repository and a read-only query to the configured project database. No Reddit or Google Trends network request was made and no source records were changed.

## Dataset A: dashboard Google News experiment

The task describes 316 candidates collected 2026-12-01 through 2026-12-10, of which 252 were processed and 64 rejected. Those values have no matching saved export or report in this repository. The configured database holds a separate Google News set of 190 documents only. Therefore Dataset A's figures remain user-provided but unverified; its field-level missingness, duplicates, source identifiers, and preprocessing cannot be independently audited here.

## Dataset B: offline BERTopic corpus

- Source file: `backend/evaluation_data/corpus.csv` (CSV), 190 rows, 190 unique document IDs, 0 duplicate IDs, 0 duplicate full rows, 0 duplicate normalized texts.
- Publication timestamps: 2026-10-23T07:00:00+00:00 through 2026-11-20T04:52:28+00:00 UTC; collected timestamps: 2026-11-20T03:45:39.925730+00:00 through 2026-11-20T15:07:24.925890+00:00 UTC, a single batch on 2026-11-20.
- Source/status: {'google_news': 190}; {'rss_only': 190}. All titles, descriptions, normalized text, publication and collection timestamps, URLs, and content hashes are present. `article_method` is blank for all 190 records. This is RSS-only content, not full articles.
- Available identifiers: unique local `document_id`, URL and content hash; no separate `external_id` column. Assignment file `backend/evaluation_data/bertopic_results/topic_assignments.csv` has 190 rows and its IDs exactly match the corpus. The experiment report records 16 non-noise topics, 153 assigned documents and 37 noise records.
- Collection/preprocessing evidence: Google News RSS; the corpus stores `normalized_text` and MiniLM embeddings, but this audit does not infer undocumented feed queries or preprocessing operations. Export report: `backend/evaluation_data/export_report.json`.

## Dataset C: Google Trends export

The task describes an India export of 53 weekly relative-interest observations from 2025-12-07 through 2026-12-06 for five queries. No corresponding CSV/XLSX or stored database observations were found, so date labels, exact column headers, values, missingness, and duplicates are not verifiable. Google Trends values are relative 0-100 interest, not absolute searches. See `outputs/google_trends_validation.json`.

## Reddit access and source coverage

No Reddit rows are in the configured database and no authorised export or RFR approval evidence was found. The ignored `.env` contains key names for Reddit OAuth credentials, but credential presence does not establish RFR authorization. Values were not displayed or used. The candidate sampling frame is documented in `sampling_frame.csv`; all five communities remain proposed, none sampled. Current Reddit guidance identifies Reddit for Researchers as the authorised path for research data access and limits eligibility; see [Reddit research access](https://support.reddithelp.com/hc/en-us/articles/14945211791892-Developer-Platform-Accessing-Reddit-Data) and [RFR program](https://support.reddithelp.com/hc/en-us/articles/49381918834964-Reddit-for-Researchers-Program).

## Fusion readiness

The aligned weekly file contains headers only and zero observed rows. No source values were forward-filled or replaced with zero. The 190 Google News corpus is a different Dataset B, and no validated mapping connects its 16 BERTopic topics to the five query categories. No valid Google News weekly baseline or fusion experiment can be calculated from current evidence.
