# Multisource evaluation data handling

`raw/` is reserved for the unmodified original Google Trends export and an authorised Reddit for Researchers export. `processed/` is reserved for minimized, cleaned derivatives. Neither contains source data at this time. Do not place Reddit content here until RFR access has been approved for this project. Do not commit any future raw or processed user content; obey RFR retention and removal requirements.

The proposed sampling period is 2025-12-07 inclusive through 2026-12-07 exclusive (UTC), matching the task-described Trends export. The fixed candidate frame is recorded in `../outputs/sampling_frame.csv`. Only post submissions are planned; no usernames or profile URLs are retained. See `../scripts/import_authorized_reddit_export.py` for the fail-closed offline importer.
