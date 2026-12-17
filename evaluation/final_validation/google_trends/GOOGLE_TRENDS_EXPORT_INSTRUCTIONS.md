# Google Trends manual export instructions

## Current status

The original Trends CSV/XLSX was not found in the repository, Downloads, or expected input path. No observations were recreated. The earlier manuscript's statement of 53 weekly observations is not independently verified. Put the untouched official CSV at:

`evaluation/multisource/data/google_trends_india_2025_2026.csv`

Also create `evaluation/multisource/data/google_trends_metadata.json` using `google_trends_metadata.example.json`. The sidecar captures settings not guaranteed to be encoded in the CSV.

## Export procedure

1. Open [Google Trends Explore](https://trends.google.com/trends/explore).
2. Select **Search term** consistently for all five entries (do not mix a Google Trends entity/topic with a literal term).
3. Add all five terms in the same comparison:
   - Generative AI
   - AI agents
   - Large language models
   - Retrieval-augmented generation
   - Multimodal AI
4. Set location to **India**, time range to **Custom: 7 December 2025 through 6 December 2026**, and search type to **Web Search**. Keep the same category, term type, geography, time span and property for each comparison.
5. Confirm that the chart frequency is weekly. Do not re-scale or combine independent exports. If the interface does not offer the requested weekly interval for this range, record the actual frequency and stop; do not resample to fabricate weekly values.
6. From the chart menu choose **Download CSV**. Google's official help describes exporting chart data as CSV from the chart's download control and asks that reused Trends data be attributed to Google: [Export, embed and cite Trends data](https://support.google.com/trends/answer/4365538?hl=en-IN).
7. Preserve the downloaded file unchanged at the expected path. Save a screenshot or notes showing India, dates, Web Search, and all five search terms. Record the export timestamp in the metadata sidecar.
8. Run `python evaluation/final_validation/google_trends/validate_google_trends.py`. The validation calculates the actual observation count, date coverage, missing and duplicate weeks, missing values, column matching, and score range. It does not assume 53 rows.

Google Trends values are relative, normalized interest indices (0-100 under the export's comparison settings), not absolute search counts or search volumes. A zero is an observed value and is not missing. The derived clean file keeps the original numeric values; the original CSV is never edited.
