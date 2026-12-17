# Updated reviewer response draft

## Reviewer issue 1: Dataset size, collection period, and Reddit communities

The revised manuscript distinguishes Dataset A, the 257-record Google News RSS candidate corpus (publication dates 3 November–1 December 2026; 133 publishers; US-configured feeds; collection timestamp unavailable), from Dataset B, the separate 190-record experimental corpus (publication dates 23 October–20 November 2026; collected in one batch on 20 November). Dataset A has a 96-record preliminary queue (48 Include, 40 Needs full-text review, 8 Exclude); none are presented as final human decisions. No article bodies were retrieved from this queue because all links were Google News RSS paths disallowed by robots policy. The 60-row annotation workbook has blank human fields. No Reddit records or communities were sampled.

## Reviewer issue 2: Reddit and Google Trends combination and weighting

The manuscript describes the configured weights (growth 0.30, momentum 0.20, engagement 0.15, novelty 0.15, Google Trends 0.10, cross-source activity 0.10), available-weight renormalization, missing-as-unavailable handling, and 0.50 coverage threshold. These are implementation settings, not optimized or empirically validated weights. The original Trends export is missing, and no authorized Reddit observations were collected; the fusion experiment is therefore not evaluable. Known limits of cross-source counting and engagement normalization are disclosed.

## Evidence updates and limitations

Verified coherence for Dataset B is C_v mean 0.433423 and canonical sliding-window NPMI mean −0.243980 over 16 non-noise topics; historical document-level NPMI mean −0.2757 and median −0.3319 are distinguished as a separate method. Exploratory AI pseudo-annotation comparisons are labeled AI-generated and are not represented as human reliability or framework classification accuracy. The prior 316/252/64 dashboard counts and reported 60-document human outcomes lack supporting raw evidence in the inspected materials and are no longer reported as verified findings.

This response remains a draft: complete human screening, provide the original Trends export if available, and recover the raw dashboard evidence before asserting those results.
