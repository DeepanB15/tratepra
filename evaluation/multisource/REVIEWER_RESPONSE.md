# Response to the two remaining reviewer comments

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
