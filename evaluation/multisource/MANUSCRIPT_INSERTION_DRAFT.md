# Manuscript insertion draft (not applied)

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
