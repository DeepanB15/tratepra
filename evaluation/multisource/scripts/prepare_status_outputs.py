"""Create auditable status artifacts from the read-only source inventory."""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "evaluation/multisource"
OUT = BASE / "outputs"
TOPICS = ["Generative AI", "AI agents", "Large language models", "Retrieval-augmented generation", "Multimodal AI"]
COMMUNITIES = ["r/MachineLearning", "r/LocalLLaMA", "r/artificial", "r/LanguageTechnology", "r/OpenAI"]
WEIGHTS = {"growth": .30, "momentum": .20, "engagement": .15, "novelty": .15, "google_trends_search_interest": .10, "cross_source_activity": .10}


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for directory in (BASE / "data/raw", BASE / "data/processed", BASE / "scripts", BASE / "figures"):
        directory.mkdir(parents=True, exist_ok=True)
    audit = json.loads((OUT / "source_audit.json").read_text(encoding="utf-8"))
    dsb = audit["dataset_b_bertopic"]
    db = audit["configured_project_database"]
    mapping = [
        {"google_trends_query_topic": topic, "reddit_category": topic, "google_news_category": topic,
         "mapping_rule": "one-to-one pre-specified semantic category; assign from post/article content, not date or subreddit alone",
         "status": "PROPOSED; requires content annotation and mapping validation before analysis"}
        for topic in TOPICS
    ]
    write_csv(OUT / "topic_mapping.csv", list(mapping[0]), mapping)
    write_csv(OUT / "sampling_frame.csv", ["community", "planned_relevance", "selection_status", "accessibility_status", "records_sampled"], [
        {"community": c, "planned_relevance": why, "selection_status": "pre-specified candidate; include all five if access permits; no outcome-based selection",
         "accessibility_status": "not checked against RFR export; Reddit research collection requires approved RFR access", "records_sampled": 0}
        for c, why in zip(COMMUNITIES, [
            "AI/ML research and technical discussion", "open-weight and local language models", "general artificial intelligence topics",
            "language technology and NLP", "OpenAI ecosystem and product discussion"])
    ])
    aligned_columns = ["week_start_utc", "week_end_utc", "topic", "reddit_post_count", "reddit_comment_count", "reddit_score_median",
                       "reddit_comment_count_per_post_mean", "google_trends_relative_interest", "google_news_activity_count",
                       "reddit_coverage_complete", "trends_observed", "news_observed", "source_coverage", "eligible_for_two_source_fusion"]
    write_csv(OUT / "aligned_weekly_topic_signals.csv", aligned_columns, [])
    coverage_rows = [{"topic": topic, "trends_declared_observations": 53, "trends_verified_observations": "",
                      "trends_export_found": False, "reddit_records_in_project_database": db["reddit_records"],
                      "reddit_authorised_export_found": False, "reddit_coverage_weeks_verified": 0,
                      "google_news_matching_weekly_series_verified": False, "observed_aligned_topic_weeks": 0,
                      "fusion_eligible_topic_weeks": 0, "status": "UNAVAILABLE: required source observations absent"} for topic in TOPICS]
    write_csv(OUT / "weekly_coverage_report.csv", list(coverage_rows[0]), coverage_rows)

    gt_validation = {
        "status": "SOURCE FILE NOT FOUND; USER-DESCRIBED INVENTORY NOT INDEPENDENTLY VERIFIED",
        "repository_export_path": None, "user_described_geography": "India", "user_described_observation_count": 53,
        "verified_observation_count": None, "user_described_period": {"start": "2025-12-07", "end": "2026-12-06"},
        "verified_date_min": None, "verified_date_max": None, "user_described_topics": TOPICS,
        "verified_columns": None, "verified_values": False, "database_google_trends_records": db["google_trends_records"],
        "values_are_relative_interest_not_absolute_search_counts": True,
        "reason": "No original Google Trends CSV/XLSX was found in the repository and no google_trends records exist in the configured project database. The 53-observation description is taken from the task, not validated from values."
    }
    (OUT / "google_trends_validation.json").write_text(json.dumps(gt_validation, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    reddit_summary = {
        "status": "NOT COLLECTED; NO AUTHORISED EXPORT FOUND",
        "reddit_rfr_approval_established": False, "reddit_oauth_credential_keys_present_in_ignored_dotenv": audit["reddit"]["access_presence_only"]["reddit_credentials_keys_present_in_dotenv"],
        "credentials_used": False, "api_calls_made": 0, "authorised_export_path": None,
        "records_retrieved": None, "records_in_project_database": db["reddit_records"], "records_per_subreddit": {c: 0 for c in COMMUNITIES},
        "collection_period_proposed_utc": {"start_inclusive": "2025-12-07T00:00:00Z", "end_exclusive": "2026-12-07T00:00:00Z"},
        "sampling_frame": COMMUNITIES, "content_type_proposed": "submissions/posts only; comments represented only by comment_count",
        "retrieval_method_proposed": "RFR-authorised research export; offline minimisation importer supplied; no generic OAuth search",
        "reason": "No approval evidence or authorised RFR data export was found. Configured OAuth client keys do not establish research approval."
    }
    (OUT / "reddit_collection_summary.json").write_text(json.dumps(reddit_summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    experiment = {
        "status": "NOT EVALUABLE: zero verified aligned topic-week observations",
        "aligned_topic_week_observations": 0, "eligible_topic_week_observations": 0,
        "reddit_trends_overlap_observations": 0, "possible_overlap_period_from_task_specification_only": {"start": "2025-12-07", "end": "2026-12-06"},
        "source_configurations": {"A_reddit_only": "NOT EVALUABLE", "B_google_trends_only": "NOT EVALUABLE", "C_reddit_plus_google_trends": "NOT EVALUABLE", "D_google_news_only": "NOT EVALUABLE: no verified five-category weekly news series"},
        "topic_ranking_changes": None, "rank_correlations": None, "cross_source_agreement": None,
        "score_stability": None, "sensitivity_analysis": "NOT EVALUABLE: no observed signals; no alternative weights were selected or scored",
        "classification_metrics": None, "ground_truth": "none identified",
        "reason": "No authorised Reddit records and no verifiable Google Trends export. The 190-record Google News corpus is a separate short RSS snapshot and has no verified mapping to the five weekly query categories."
    }
    (OUT / "fusion_experiment_results.json").write_text(json.dumps(experiment, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    method = {
        "configured_weights": WEIGHTS, "weight_sum": round(sum(WEIGHTS.values()), 8), "weights_are_heuristic_not_optimised": True,
        "trend_score_equation": "T = sum(w_i * s_i for available signals) / sum(w_i for available signals)",
        "coverage_equation": "C = sum(w_i for available signals) / sum(w_i for configured signals)",
        "coverage_threshold": 0.50, "score_withheld_below_threshold": True,
        "missing_values_are_zero": False, "available_weights_renormalised": True,
        "implementation_inspection": {
            "reddit_activity": "Counts by fitted topic and consecutive configured windows can feed temporal growth/momentum; no Reddit records here.",
            "reddit_engagement": "log1p(max(score,0)) + 2*log1p(num_comments), averaged within topic, then percentile-ranked across observed topics; no community-size or impression normalization is implemented.",
            "google_trends": "Query time series are matched by simple token overlap with topic terms; search interest is normalized change from first-third to last-third and needs at least six points. No explicit weekly topic-key alignment is performed in the existing pipeline.",
            "cross_source": "Current cross-source score is 100 * observed text-source count / configured text-source count when at least two text connectors are configured. Google Trends is excluded from text source count. It can be positive with only one observed text source, so it is not a strict multi-source corroboration measure.",
            "score_coverage": "Existing trend_score renormalizes available configured weights and withholds the score below 0.50 coverage.",
            "normalization": "Growth and momentum are clipped to 0-100; engagement uses cross-topic percentiles; novelty is cosine distinctiveness x100; search-interest change is normalized by the growth mapping. Reddit raw score is not equated to Trends 0-100."
        },
        "required_changes_before_claiming_empirical_fusion": ["RFR-authorized Reddit export and documented coverage", "verified Google Trends export/metadata", "topic-content mapping", "weekly UTC alignment", "strict corroboration from at least two independently observed sources", "within-community or exposure-aware Reddit normalization"],
    }
    (OUT / "fusion_methodology.json").write_text(json.dumps(method, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    data_quality = f'''# Multisource data quality and provenance audit

Audit generated from the repository and a read-only query to the configured project database. No Reddit or Google Trends network request was made and no source records were changed.

## Dataset A: dashboard Google News experiment

The task describes 316 candidates collected 2026-12-01 through 2026-12-10, of which 252 were processed and 64 rejected. Those values have no matching saved export or report in this repository. The configured database holds a separate Google News set of 190 documents only. Therefore Dataset A's figures remain user-provided but unverified; its field-level missingness, duplicates, source identifiers, and preprocessing cannot be independently audited here.

## Dataset B: offline BERTopic corpus

- Source file: `backend/evaluation_data/corpus.csv` (CSV), {dsb['rows']} rows, {dsb['unique_document_ids']} unique document IDs, {dsb['duplicate_document_ids']} duplicate IDs, {dsb['duplicate_full_rows']} duplicate full rows, {dsb['duplicate_normalized_text']} duplicate normalized texts.
- Publication timestamps: {dsb['published_dates']['minimum_utc']} through {dsb['published_dates']['maximum_utc']} UTC; collected timestamps: {dsb['collected_dates']['minimum_utc']} through {dsb['collected_dates']['maximum_utc']} UTC, a single batch on 2026-11-20.
- Source/status: {dsb['source_counts']}; {dsb['article_status_counts']}. All titles, descriptions, normalized text, publication and collection timestamps, URLs, and content hashes are present. `article_method` is blank for all {dsb['rows']} records. This is RSS-only content, not full articles.
- Available identifiers: unique local `document_id`, URL and content hash; no separate `external_id` column. Assignment file `backend/evaluation_data/bertopic_results/topic_assignments.csv` has {dsb['assignment_rows']} rows and its IDs exactly match the corpus. The experiment report records 16 non-noise topics, 153 assigned documents and 37 noise records.
- Collection/preprocessing evidence: Google News RSS; the corpus stores `normalized_text` and MiniLM embeddings, but this audit does not infer undocumented feed queries or preprocessing operations. Export report: `backend/evaluation_data/export_report.json`.

## Dataset C: Google Trends export

The task describes an India export of 53 weekly relative-interest observations from 2025-12-07 through 2026-12-06 for five queries. No corresponding CSV/XLSX or stored database observations were found, so date labels, exact column headers, values, missingness, and duplicates are not verifiable. Google Trends values are relative 0-100 interest, not absolute searches. See `outputs/google_trends_validation.json`.

## Reddit access and source coverage

No Reddit rows are in the configured database and no authorised export or RFR approval evidence was found. The ignored `.env` contains key names for Reddit OAuth credentials, but credential presence does not establish RFR authorization. Values were not displayed or used. The candidate sampling frame is documented in `sampling_frame.csv`; all five communities remain proposed, none sampled. Current Reddit guidance identifies Reddit for Researchers as the authorised path for research data access and limits eligibility; see [Reddit research access](https://support.reddithelp.com/hc/en-us/articles/14945211791892-Developer-Platform-Accessing-Reddit-Data) and [RFR program](https://support.reddithelp.com/hc/en-us/articles/49381918834964-Reddit-for-Researchers-Program).

## Fusion readiness

The aligned weekly file contains headers only and zero observed rows. No source values were forward-filled or replaced with zero. The 190 Google News corpus is a different Dataset B, and no validated mapping connects its 16 BERTopic topics to the five query categories. No valid Google News weekly baseline or fusion experiment can be calculated from current evidence.
'''
    (OUT / "data_quality_report.md").write_text(data_quality, encoding="utf-8")

    report = f'''# Multisource experiment and methodology report

## Status

**Empirical Reddit + Google Trends fusion is not evaluable from the repository evidence.** No authorised Reddit observations and no original Google Trends export were available. This report distinguishes records in the files/database from descriptions supplied in the task.

## Dataset separation and audit

| Dataset | Period | Geography | Communities / queries | Initial records/observations | Final eligible | Method and experimental role |
|---|---|---|---|---:|---:|---|
| A: dashboard candidate set | 2026-12-01 to 2026-12-10 (task description) | Not documented | Google News candidate records | 316 described | 252 processed; 64 rejected described | No corresponding artifact found; counts not independently verified. Dashboard experiment. |
| B: offline BERTopic corpus | Publication dates 2026-10-23 to 2026-11-20; collected in one batch 2026-11-20 | Not documented in export | Google News RSS | 190 verified | 190 corpus rows; 153 assigned and 37 noise | `backend/evaluation_data/corpus.csv`, exact-ID match to saved assignments; separate offline topic-model evaluation. |
| C: Google Trends export | 2025-12-07 to 2026-12-06 (task description) | India (task description) | Five query topics in `outputs/topic_mapping.csv` | 53 weekly observations described | Unknown; source absent | No CSV/XLSX found; observations/values not verified. Relative-interest series, not search counts. |
| Reddit research sample | Proposed 2025-12-07 through 2026-12-06 UTC | Not specified | Five pre-specified candidate communities in `sampling_frame.csv` | Not collected | 0 available in project database; total retrievable unknown | RFR export and approval absent. No research access was attempted. |

Dataset A, B and C are not pooled. The complete field-level audit, path and missingness details are in `outputs/source_audit.json` and `outputs/data_quality_report.md`.

## Reddit access and proposed design

No approval evidence or authorised Reddit for Researchers export is in the repository. `.env` has Reddit OAuth key names, but they were neither printed nor used; credentials do not establish research approval. Reddit's current researcher guidance directs research data access through RFR. Thus there were zero collected Reddit records, zero sampled subreddits and no actual Reddit collection interval. The importer in `scripts/import_authorized_reddit_export.py` accepts only a local RFR export and fails closed unless an approval record and explicit approval flags are supplied. It does not contact Reddit.

The pre-specified candidate frame is r/MachineLearning (AI/ML research), r/LocalLLaMA (local/open-weight models), r/artificial (general AI), r/LanguageTechnology (language/NLP), and r/OpenAI (OpenAI ecosystem). These are topic rationales only; availability, community rules and actual coverage must be verified in an approved RFR export before final inclusion. Planned unit: submissions/posts, with comment count as a field; no comment text collection. Proposed period is UTC 2025-12-07 inclusive to 2026-12-07 exclusive to match the stated Trends span. Include records in that time interval and fixed candidate frame with a title or self-text and available timestamp; exclude deleted/removed, undated/out-of-window, duplicate IDs, and records outside the pre-registered communities. No author identifiers are retained. No Reddit-derived model training is proposed.

## Query mapping and weekly alignment

The mapping table proposes one query-topic to one semantic category for each of the five stated queries. It is a design mapping, not labels observed in data. The future alignment script joins on `(week_start_utc, topic)`, uses Sunday-through-Saturday UTC windows (matching the declared Trends start-date convention), and requires a Reddit coverage table before treating an empty complete window as zero posts. Incomplete Reddit coverage remains null. Google Trends values are preserved on their relative 0-100 scale. No forward filling is allowed. Optional Google News counts require a separately validated weekly series with the same topic mapping.

`outputs/aligned_weekly_topic_signals.csv` has the specified schema and zero data rows. `outputs/weekly_coverage_report.csv` records no verified overlap. **Observed aligned topic-week observations: 0; fusion-eligible topic-week observations: 0.** The proposed period overlap from the task description is not evidence of observed overlap. There is no valid ranking, rank correlation, agreement, stability, or weight sensitivity result. No accuracy/precision/recall/F1 were computed because there is no independent ground truth.

## Existing trend score and weighting audit

The checked-in configuration matches the stated six heuristic weights: growth 0.30, momentum 0.20, engagement 0.15, novelty 0.15, Google Trends search interest 0.10, cross-source activity 0.10 (sum 1.00). These are configured heuristics, not empirically optimised weights. The implementation uses `T = sum(w_i*s_i for available signals)/sum(w_i for available signals)` and `C = sum(w_i for available signals)/sum(w_i for configured signals)`; values are reported only for `C >= 0.50`. Missing signals are `None`, available weights are renormalised, and low-coverage score is withheld.

- Reddit post counts feed document/topic volumes and temporal growth/momentum. The checked-in growth maps -100%, 0%, +100% to 0, 50, 100; momentum maps -100/0/+100 percentage points to 0/50/100.
- Reddit engagement is `log1p(max(score,0)) + 2*log1p(comment_count)`, averaged within topic and percentile-ranked across topics. It does not normalise for community size or impressions; scores across communities may therefore be incomparable.
- Google Trends is currently matched by simple token overlap between query and topic terms, then transformed as first-third versus last-third relative-interest change (minimum six points) to 0-100. This is not a verified weekly five-topic join and carries no explicit geography check in the scoring path.
- Novelty is topic-centroid distinctiveness against previous runs (0-100); it is not a direct Reddit/Trends value.
- **Implementation gap:** current `cross_source_activity` counts configured and observed text connectors only; Google Trends is excluded from its source count. When at least two text connectors are configured it can return a positive value even when only one text source was observed. This is not strict cross-source corroboration. The code also lacks community-size/exposure normalisation and explicit weekly topic-key fusion. These limitations are documented, not silently changed; original weights and scoring were not modified.

## Controlled comparison and limitations

Configurations A Reddit-only, B Trends-only, C combined, and D Google News-only are all marked **NOT EVALUABLE** in `outputs/fusion_experiment_results.json`. There is no aligned input sample; Dataset B is a separate 190-row Google News RSS snapshot, with no verified mapping to the five query categories or adequate multiweek coverage. Alternative weights were not applied to missing data. No claims of improved early detection, predictive accuracy, or fusion benefit are supported.

The full repository audit and evidence files are in `outputs/`. No figures were created because a chart with zero verified aligned observations would be illustrative rather than experimental.
'''
    (BASE / "MULTISOURCE_EXPERIMENT_REPORT.md").write_text(report, encoding="utf-8")

    response = '''# Response to the two remaining reviewer comments

## Comment 1: "Dataset size, collection period and Reddit communities are unclear."

**Previous status:** Partially addressed.

**Work and evidence:** Audited the repository files and queried the configured project database read-only. Dataset B is verified as 190 unique Google News RSS documents in `backend/evaluation_data/corpus.csv`, published from 2026-10-23 07:00:00 UTC to 2026-11-20 04:52:28 UTC and collected in one batch on 2026-11-20. Saved assignments align exactly; 153 are assigned and 37 are noise across 16 non-noise topics. Dataset A's described 316/252/64 counts and 2026-12-01 to 2026-12-10 period have no matching export/report in the repository. Dataset C's described 53 India weekly observations (2025-12-07 to 2026-12-06) also has no CSV/XLSX to inspect. No Reddit observations or authorised export were found; the database has zero Reddit rows. The proposed five-community frame and rationale are in `outputs/sampling_frame.csv`.

**Manuscript location/page:** Dataset Description and Social Media Data Acquisition sections are the intended locations. No manuscript DOCX/PDF exists in the repository, so page numbers and edits to IEEE layout cannot be verified.

**Final status: PARTIALLY ADDRESSED.** The 190-document dataset is reproducibly described. The dashboard and Trends artifacts are not independently verifiable, and no Reddit dataset size, sampled communities, or collection dates can truthfully be reported.

## Comment 2: "Reddit and Google Trends combination and weighting are insufficiently explained."

**Previous status:** Partially addressed.

**Work and evidence:** Documented the six configured heuristic weights (0.30, 0.20, 0.15, 0.15, 0.10, 0.10), their 1.00 sum, 0-100 normalization, missing-value renormalization, and 0.50 coverage threshold in `outputs/fusion_methodology.json` and `MULTISOURCE_EXPERIMENT_REPORT.md`. Inspected `backend/app/intelligence/trend_score.py`, `backend/app/intelligence/engagement.py`, `backend/app/intelligence/temporal_analysis.py`, and `backend/app/services/trend_run_service.py`. Identified that current cross-source activity excludes Google Trends and can be positive with one observed text source; Reddit engagement has no community-size/exposure adjustment; current search matching is token overlap rather than explicit weekly topic alignment. Provided the topic map, coverage schema and guarded RFR export importer. No fusion result was generated: the aligned weekly file has zero rows because no authorised Reddit export or verifiable Trends export is present.

**Manuscript location/page:** Multi-Source Signal Fusion and Trend Score and Weighting are intended locations. Page numbers cannot be identified without the source manuscript.

**Final status: PARTIALLY ADDRESSED.** The design and implementation limits are now explicit and reproducible, but an evidence-supported fusion comparison awaits authorised and validated source data.
'''
    (BASE / "REVIEWER_RESPONSE.md").write_text(response, encoding="utf-8")

    insertion = '''# Manuscript insertion draft (not applied)

The source ICOECA manuscript DOCX/PDF was not present in this repository. This text is a factual draft for insertion after the manuscript is supplied; it is not a replacement or revised IEEE paper. Do not add invented Reddit or Trends results.

## Abstract (safe replacement sentence)

The current empirical analysis uses a separately defined, single-batch corpus of 190 Google News RSS records. Reddit and Google Trends are components of the proposed scoring design, but no aligned Reddit and Google Trends observations were available for empirical fusion evaluation; therefore this study does not claim measured gains in early detection from multi-source fusion.

## Social Media Data Acquisition / Dataset Description

The study distinguishes three datasets. The dashboard candidate set is described in project notes as 316 Google News candidates collected from 1 to 10 December 2026, with 252 processed and 64 rejected; the source export was unavailable for this revision, so these counts could not be independently checked. The offline BERTopic dataset is verified in `backend/evaluation_data/corpus.csv`: 190 unique Google News RSS records published from 23 October to 20 November 2026 and collected in one batch on 20 November 2026. All 190 are RSS-only records; publication timestamps, titles, descriptions and normalized text are present. BERTopic assigned 153 documents to 16 non-noise topics and marked 37 as noise. A separate Google Trends dataset is described as 53 weekly India relative-interest observations from 7 December 2025 to 6 December 2026 for five query topics, but its source export was unavailable and these details remain unverified in the present repository audit. These datasets are not pooled.

No Reddit records were collected for the current revision. The candidate sampling frame is r/MachineLearning, r/LocalLLaMA, r/artificial, r/LanguageTechnology, and r/OpenAI; these are proposed communities, not sampled communities. Reddit acquisition is contingent on approved Reddit for Researchers access. Consequently, the manuscript must not report Reddit sample counts, collection dates, or observed community coverage.

## Data Preprocessing

For the verified offline corpus, analysis uses the saved `normalized_text`; the records contain Google News RSS titles and descriptions and are marked RSS-only. No full article text is asserted. The separate dashboard and Trends preprocessing could not be audited without their source exports. No Reddit text preprocessing was performed.

## Multi-Source Signal Fusion / Trend Score and Weighting

The configured Trend Score is a heuristic: T = sum(w_i s_i over available indicators) / sum(w_i over available indicators), with C = sum(w_i over available indicators) / sum(w_i over configured indicators). The configured weights are growth 0.30, momentum 0.20, engagement 0.15, novelty 0.15, Google Trends search interest 0.10 and cross-source activity 0.10 (sum 1.00). Scores are withheld when C < 0.50; missing indicators are unavailable rather than zero, and available weights are renormalized. Growth and momentum are mapped to 0-100; Reddit engagement is log-scaled and percentile-ranked across topics; Google Trends retains its relative-interest interpretation and its configured signal is a normalized temporal change. These are configured heuristic weights, not weights optimized on held-out outcomes.

The current implementation does not implement a validated Reddit/Trends weekly fusion experiment. Its cross-source term currently counts text connectors, excludes Google Trends, and can be nonzero when just one text source is observed. Reddit engagement is not adjusted for community size or impressions. These limitations preclude interpreting the configured score as demonstrated cross-source corroboration.

## Experimental Setup / Results / Comparison / Discussion / Limitations / Conclusion

No source-aligned topic-week observations were available: Reddit access/export was absent and the described Google Trends export was not found. Thus Reddit-only, Trends-only, combined and Google News-only comparisons, ranking changes, correlations, coverage statistics, and sensitivity analyses are not evaluable. No ground truth supports predictive metrics. The empirical evidence should be described as the separate 190-record Google News topic-model experiment; claims that Reddit/Google Trends fusion improves early detection require a prospective, aligned evaluation after authorised data access and a validated topic mapping.
'''
    (BASE / "MANUSCRIPT_INSERTION_DRAFT.md").write_text(insertion, encoding="utf-8")

    readme = '''# Multisource evaluation data handling

`raw/` is reserved for the unmodified original Google Trends export and an authorised Reddit for Researchers export. `processed/` is reserved for minimized, cleaned derivatives. Neither contains source data at this time. Do not place Reddit content here until RFR access has been approved for this project. Do not commit any future raw or processed user content; obey RFR retention and removal requirements.

The proposed sampling period is 2025-12-07 inclusive through 2026-12-07 exclusive (UTC), matching the task-described Trends export. The fixed candidate frame is recorded in `../outputs/sampling_frame.csv`. Only post submissions are planned; no usernames or profile URLs are retained. See `../scripts/import_authorized_reddit_export.py` for the fail-closed offline importer.
'''
    (BASE / "data/README.md").write_text(readme, encoding="utf-8")
    (BASE / "data/.gitignore").write_text("raw/*\n!raw/README.md\nprocessed/*\n!processed/README.md\n", encoding="utf-8")
    (BASE / "data/raw/README.md").write_text("No raw source exports are present. Place only original, authorised exports here after access approval. This directory is git-ignored.\n", encoding="utf-8")
    (BASE / "data/processed/README.md").write_text("No processed source records are present. Put minimized, access-compliant derivatives here; this directory is git-ignored.\n", encoding="utf-8")
    (BASE / "figures/README.md").write_text("No figures were generated: there are zero verified aligned weekly observations.\n", encoding="utf-8")
    (BASE / "outputs/README.md").write_text("Status outputs contain source audits, empty alignment schema, coverage, fusion readiness, and method metadata. No Reddit or Google Trends observations are stored.\n", encoding="utf-8")
    (BASE / "EXECUTION_LOG.md").write_text(f'''# Execution log

- Audit timestamp: {audit['audit_created_utc']} UTC.
- Read-only repository scan: 190-record Dataset B corpus, topic assignments and experiment/export reports identified; no manuscript DOCX/PDF, Google Trends export, or authorised Reddit export identified.
- Read-only database query: available; source summary contains {sum(r['records'] for r in db['source_counts'])} Google News documents and zero Reddit and zero Google Trends records. No DB writes were issued.
- Credentials: only key-name presence was checked in ignored `.env`; no values printed, no Reddit or Google Trends requests issued.
- ID/record validation: Dataset B corpus and assignments each have 190 unique document IDs with exact set equality; publication and collection ranges are captured in `outputs/source_audit.json`.
- Dataset A and Dataset C counts remain task-provided descriptions, not independently verified from files.
- RFR guarded importer and Trends/alignment scripts prepared. No collection or model inference performed.
- Aligned weekly output created with header and zero records; coverage report marks all five categories unavailable. No scores, ranks, correlations, sensitivity results, or plots fabricated.
- Original corpus, assignments, topic terms, coherence results, annotation workbooks and configured weights were not changed.
- Validation to run: Python syntax compile of scripts; JSON/CSV schema and configured-weight sum checks. Full alignment/fusion validation is blocked pending source exports.
''', encoding="utf-8")
    print(json.dumps({"status_outputs_written": True, "aligned_rows": 0, "weight_sum": sum(WEIGHTS.values()), "source_audit": "outputs/source_audit.json"}))


if __name__ == "__main__":
    main()
