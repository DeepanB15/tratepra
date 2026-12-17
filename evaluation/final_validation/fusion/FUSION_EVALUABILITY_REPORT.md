# Fusion evaluability report

Audit timestamp (UTC): 2026-12-17T13:39:53.639780+00:00

**Status: NOT_EVALUABLE.** There are no authorized Reddit observations and the original Google Trends export is missing. Therefore no compatible, aligned topic-week observations exist and no empirical fusion experiment, ranking comparison, correlation, sensitivity analysis, or fusion-performance claim is supported.

## Existing configured score

The inspected production implementation uses weights: growth 0.30, momentum 0.20, engagement 0.15, novelty 0.15, google_trends 0.10, cross_source_activity 0.10; sum = 1.00. For available signals, it renormalizes available weights: T = sum(wᵢsᵢ)/sum(wᵢ). Coverage is C = available configured weight / total configured weight. It withholds the score when C < 0.50. Missing values are unavailable (`None`), not zero. The implementation was not modified.

## Evidence and limitations

- No aligned Reddit and Trends topic-week observations are available.
- Trends mapping and coverage cannot be validated until the actual export is supplied. Google Trends values are relative interest, not absolute search counts.
- Cross-source activity currently counts observed text connectors and excludes Trends; with one observed text source it may still produce a positive value. It should not be interpreted as independent corroboration in that state.
- Reddit engagement uses log-transformed score/comments and topic-level percentile normalization; no community-size or exposure adjustment is present. Cross-community engagement is not established as comparable.
- Dataset B (190 Google News records) is not an aligned replacement for the missing multi-source weekly data.

No scoring changes or empirical fusion calculations were performed.
