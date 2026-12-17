# Multisource experiment and methodology report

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
