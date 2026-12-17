# Source inventory

Audit timestamp (UTC): 2026-12-17T13:01:57.761903+00:00

Inventory includes the repository source exports and screening workbooks, matching uploaded copies in Downloads, available prior evaluation artifacts, and ICOECA manuscript versions in Downloads. Files are read-only; no original was modified.

## Source files and metadata

For CSV files, rows/columns, identifiers, URLs, blank cells, date ranges, and duplicate counts are recorded below. For XLSX files, all sheet names and sheet dimensions are included; record counts are measured beneath detected ID headers, not from title/summary rows.

### `C:/Users/Deepan B/Desktop/Tratepra/backend/evaluation_data/bertopic_results/coherence_results.json`

- Format: JSON; size: 4,110 bytes; modified UTC: 2026-12-13T14:11:47.035684+00:00; role: source/user-supplied; SHA-256: `d7c7fa683ade661f90cdc1f0f96192f75214042164324ae620ba6d7d0ce2bb99`.

### `C:/Users/Deepan B/Desktop/Tratepra/backend/evaluation_data/bertopic_results/topic_assignments.csv`

- Format: CSV; size: 34,036 bytes; modified UTC: 2026-12-13T14:02:49.443476+00:00; role: source/user-supplied; SHA-256: `9607dfe40ec2869e8f95edd94be98a45920745555a1d62ba6dfe48898c20f8be`.
- Shape: 190 x 6; IDs: {'document_id': 190} (duplicates {'document_id': 0}); URLs: {} (unique {}, duplicates {}).
- Columns: `document_id, source, title, published_at, topic_id, topic_probability`.
- Blank cells by column: `{"document_id": 0, "source": 0, "title": 0, "published_at": 0, "topic_id": 0, "topic_probability": 0}`.
- Date ranges (UTC): `{"published_at": {"min": "2026-10-23T07:00:00+00:00", "max": "2026-11-20T04:52:28+00:00", "missing": 0}}`.

### `C:/Users/Deepan B/Desktop/Tratepra/backend/evaluation_data/bertopic_results/topic_terms.json`

- Format: JSON; size: 2,981 bytes; modified UTC: 2026-12-13T14:02:49.445471+00:00; role: source/user-supplied; SHA-256: `ebf666d10e29ad7585c56f8ef50994af7429ffed2c672c61d1651ed49b819e50`.

### `C:/Users/Deepan B/Desktop/Tratepra/backend/evaluation_data/corpus.csv`

- Format: CSV; size: 178,402 bytes; modified UTC: 2026-12-12T18:11:32.112007+00:00; role: source/user-supplied; SHA-256: `d739fd6e8aafadcc054aa877aa30f831837b4887216e12e92d172cdbb8712f6c`.
- Shape: 190 x 13; IDs: {'document_id': 190} (duplicates {'document_id': 0}); URLs: {'url': 190} (unique {'url': 190}, duplicates {'url': 0}).
- Columns: `document_id, source, title, description, normalized_text, published_at, collected_at, article_status, article_method, content_hash, embedding_model, embedding_text_hash, url`.
- Blank cells by column: `{"document_id": 0, "source": 0, "title": 0, "description": 0, "normalized_text": 0, "published_at": 0, "collected_at": 0, "article_status": 0, "article_method": 190, "content_hash": 0, "embedding_model": 0, "embedding_text_hash": 0, "url": 0}`.
- Date ranges (UTC): `{"published_at": {"min": "2026-10-23T07:00:00+00:00", "max": "2026-11-20T04:52:28+00:00", "missing": 0}, "collected_at": {"min": "2026-11-20T03:45:39.925730+00:00", "max": "2026-11-20T15:07:24.925890+00:00", "missing": 0}}`.

### `C:/Users/Deepan B/Desktop/Tratepra/research/evaluation/dataset/candidate_article_content.csv`

- Format: CSV; size: 237,216 bytes; modified UTC: 2026-12-11T16:42:07.662370+00:00; role: source/user-supplied; SHA-256: `40bf768ebd96e02ea64bef07b7155b0a41c66bcd749c7e07644c75a0daf2aa64`.
- Shape: 257 x 9; IDs: {'id': 257} (duplicates {'id': 0}); URLs: {'url': 257} (unique {'url': 257}, duplicates {'url': 0}).
- Columns: `id, title, url, published_at, publisher, article_status, article_method, article_text, article_failure_reason`.
- Blank cells by column: `{"id": 0, "title": 0, "url": 0, "published_at": 0, "publisher": 0, "article_status": 0, "article_method": 0, "article_text": 257, "article_failure_reason": 0}`.
- Date ranges (UTC): `{"published_at": {"min": "2026-11-03T08:00:00+00:00", "max": "2026-12-01T15:43:40+00:00", "missing": 0}}`.

### `C:/Users/Deepan B/Desktop/Tratepra/research/evaluation/dataset/candidate_corpus.csv`

- Format: CSV; size: 395,372 bytes; modified UTC: 2026-12-11T16:39:27.820406+00:00; role: source/user-supplied; SHA-256: `bf19c9bd76adb4750b601f3e865e065ba3ef5aec5c70f97d0dd2f61ad1ff6121`.
- Shape: 257 x 8; IDs: {'id': 257} (duplicates {'id': 0}); URLs: {'url': 257, 'feed_url': 257} (unique {'url': 257, 'feed_url': 3}, duplicates {'url': 0, 'feed_url': 254}).
- Columns: `id, title, description, normalized_text, url, published_at, publisher, feed_url`.
- Blank cells by column: `{"id": 0, "title": 0, "description": 0, "normalized_text": 0, "url": 0, "published_at": 0, "publisher": 0, "feed_url": 0}`.
- Date ranges (UTC): `{"published_at": {"min": "2026-11-03T08:00:00+00:00", "max": "2026-12-01T15:43:40+00:00", "missing": 0}}`.

### `C:/Users/Deepan B/Desktop/Tratepra/research/evaluation/dataset/evaluation_candidates.csv`

- Format: CSV; size: 164,823 bytes; modified UTC: 2026-12-12T06:20:40.032022+00:00; role: source/user-supplied; SHA-256: `63f3c607c86ed1c4448c777b00e05257cf8079c55048cda728a8a39b4fe53c00`.
- Shape: 257 x 15; IDs: {'document_id': 257} (duplicates {'document_id': 0}); URLs: {'url': 257} (unique {'url': 257}, duplicates {'url': 0}).
- Columns: `document_id, title, description, publisher, published_at, url, candidate_topic, review_priority, preliminary_decision, screening_reason, event_group, full_text_review_needed, article_text_available, ground_truth_status, final_relevance_label`.
- Blank cells by column: `{"document_id": 0, "title": 0, "description": 0, "publisher": 0, "published_at": 0, "url": 0, "candidate_topic": 0, "review_priority": 0, "preliminary_decision": 0, "screening_reason": 161, "event_group": 251, "full_text_review_needed": 0, "article_text_available": 0, "ground_truth_status": 0, "final_relevance_label": 257}`.
- Date ranges (UTC): `{"published_at": {"min": "2026-11-03T08:00:00+00:00", "max": "2026-12-01T15:43:40+00:00", "missing": 0}}`.

### `C:/Users/Deepan B/Desktop/Tratepra/research/evaluation/master/Tratepra_Candidate_Screening_Consolidated_High_Priority.xlsx`

- Format: XLSX; size: 130,304 bytes; modified UTC: 2026-12-11T17:23:57.381977+00:00; role: source/user-supplied; SHA-256: `61eb5d6cbfafff57ffdc44bfebba747798ea7dd71997c6e8f4b633b1e71784d9`.
- Sheets:
  - `Summary`: 33 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 1 Review`: 21 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 2 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 3 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 4 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 5 Review`: 19 x 8 cells; detected data records=16; unique IDs=16; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Consolidated High Priority`: 99 x 8 cells; detected data records=96; unique IDs=96; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Desktop/Tratepra/research/evaluation/screening/Tratepra_Candidate_Screening_Event_Deduplicated.xlsx`

- Format: XLSX; size: 132,218 bytes; modified UTC: 2026-12-11T17:25:01.955064+00:00; role: source/user-supplied; SHA-256: `bd4e24ab3c56b78a9f79baceeda0dacc791a8d9d98567fc6177be2654b9da5eb`.
- Sheets:
  - `Summary`: 36 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 1 Review`: 21 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 2 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 3 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 4 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 5 Review`: 19 x 8 cells; detected data records=16; unique IDs=16; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Consolidated High Priority`: 99 x 8 cells; detected data records=96; unique IDs=96; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Event Deduplication`: 12 x 5 cells; detected data records=8; unique IDs=8; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Desktop/Tratepra/research/evaluation/screening/Tratepra_Candidate_Screening_Inventory_Batch1.xlsx`

- Format: XLSX; size: 89,272 bytes; modified UTC: 2026-12-11T17:00:04.313565+00:00; role: source/user-supplied; SHA-256: `993ce72e2060fef5094a10cdda7aa7ed753592dd92f0cd75be535edbfbedf459`.
- Sheets:
  - `Summary`: 10 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Desktop/Tratepra/research/evaluation/screening/Tratepra_Candidate_Screening_Inventory_Batch2.xlsx`

- Format: XLSX; size: 99,670 bytes; modified UTC: 2026-12-11T17:16:14.496762+00:00; role: source/user-supplied; SHA-256: `8b33cfb3e8f44c9b85bd6543dcca756a39447e62ee954c60e9ea7cbcb08c451b`.
- Sheets:
  - `Summary`: 16 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 1 Review`: 21 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 2 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Desktop/Tratepra/research/evaluation/screening/Tratepra_Candidate_Screening_Inventory_Batch3.xlsx`

- Format: XLSX; size: 105,158 bytes; modified UTC: 2026-12-11T17:18:11.692122+00:00; role: source/user-supplied; SHA-256: `de9bcd9b2892603f9cd22b793aa76d955b0d65286005c155fd4ef3da57950272`.
- Sheets:
  - `Summary`: 19 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 1 Review`: 21 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 2 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 3 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Desktop/Tratepra/research/evaluation/screening/Tratepra_Candidate_Screening_Inventory_Batch4.xlsx`

- Format: XLSX; size: 110,343 bytes; modified UTC: 2026-12-11T17:20:10.621734+00:00; role: source/user-supplied; SHA-256: `d6fb3fe43d133659b83482f3310e9686cb3035166b3f4e88b535e63b428ccf3b`.
- Sheets:
  - `Summary`: 22 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 1 Review`: 21 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 2 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 3 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 4 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Desktop/Tratepra/research/evaluation/screening/Tratepra_Candidate_Screening_Inventory_Batch5.xlsx`

- Format: XLSX; size: 115,152 bytes; modified UTC: 2026-12-11T17:23:21.040154+00:00; role: source/user-supplied; SHA-256: `3ea6d3c99cdb2f3d27ecff7ef9603a0ef4d2e74ee72310106f901489a9859059`.
- Sheets:
  - `Summary`: 26 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 1 Review`: 21 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 2 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 3 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 4 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 5 Review`: 19 x 8 cells; detected data records=16; unique IDs=16; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Downloads/Tratepra ICOECA 2027 formatted (1).docx`

- Format: DOCX; size: 727,909 bytes; modified UTC: 2026-12-17T06:02:44.754456+00:00; role: source/user-supplied; SHA-256: `f66b573c568ae93e4a0d43344ce7f8c5ea9dde996d5d7928b5900dc5d21234e4`.

### `C:/Users/Deepan B/Downloads/Tratepra ICOECA 2027 formatted.docx`

- Format: DOCX; size: 728,731 bytes; modified UTC: 2026-12-17T05:56:42.216313+00:00; role: source/user-supplied; SHA-256: `fc06dc3509678dff88517f71fc2c92f6b0d1dfeaf703609e718d9163d19e05fb`.

### `C:/Users/Deepan B/Downloads/Tratepra_Candidate_Screening_Consolidated_High_Priority.xlsx`

- Format: XLSX; size: 130,304 bytes; modified UTC: 2026-12-11T17:23:57.381977+00:00; role: source/user-supplied; SHA-256: `61eb5d6cbfafff57ffdc44bfebba747798ea7dd71997c6e8f4b633b1e71784d9`.
- Sheets:
  - `Summary`: 33 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 1 Review`: 21 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 2 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 3 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 4 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 5 Review`: 19 x 8 cells; detected data records=16; unique IDs=16; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Consolidated High Priority`: 99 x 8 cells; detected data records=96; unique IDs=96; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Downloads/Tratepra_Candidate_Screening_Event_Deduplicated.xlsx`

- Format: XLSX; size: 132,218 bytes; modified UTC: 2026-12-11T17:25:01.955064+00:00; role: source/user-supplied; SHA-256: `bd4e24ab3c56b78a9f79baceeda0dacc791a8d9d98567fc6177be2654b9da5eb`.
- Sheets:
  - `Summary`: 36 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 1 Review`: 21 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 2 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 3 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 4 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 5 Review`: 19 x 8 cells; detected data records=16; unique IDs=16; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Consolidated High Priority`: 99 x 8 cells; detected data records=96; unique IDs=96; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Event Deduplication`: 12 x 5 cells; detected data records=8; unique IDs=8; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Downloads/Tratepra_Candidate_Screening_Inventory_Batch1.xlsx`

- Format: XLSX; size: 89,272 bytes; modified UTC: 2026-12-11T17:00:04.313565+00:00; role: source/user-supplied; SHA-256: `993ce72e2060fef5094a10cdda7aa7ed753592dd92f0cd75be535edbfbedf459`.
- Sheets:
  - `Summary`: 10 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Downloads/Tratepra_Candidate_Screening_Inventory_Batch2.xlsx`

- Format: XLSX; size: 99,670 bytes; modified UTC: 2026-12-11T17:16:14.496762+00:00; role: source/user-supplied; SHA-256: `8b33cfb3e8f44c9b85bd6543dcca756a39447e62ee954c60e9ea7cbcb08c451b`.
- Sheets:
  - `Summary`: 16 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 1 Review`: 21 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 2 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Downloads/Tratepra_Candidate_Screening_Inventory_Batch3.xlsx`

- Format: XLSX; size: 105,158 bytes; modified UTC: 2026-12-11T17:18:11.692122+00:00; role: source/user-supplied; SHA-256: `de9bcd9b2892603f9cd22b793aa76d955b0d65286005c155fd4ef3da57950272`.
- Sheets:
  - `Summary`: 19 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 1 Review`: 21 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 2 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 3 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Downloads/Tratepra_Candidate_Screening_Inventory_Batch4.xlsx`

- Format: XLSX; size: 110,343 bytes; modified UTC: 2026-12-11T17:20:10.621734+00:00; role: source/user-supplied; SHA-256: `d6fb3fe43d133659b83482f3310e9686cb3035166b3f4e88b535e63b428ccf3b`.
- Sheets:
  - `Summary`: 22 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 1 Review`: 21 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 2 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 3 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 4 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Downloads/Tratepra_Candidate_Screening_Inventory_Batch5.xlsx`

- Format: XLSX; size: 115,152 bytes; modified UTC: 2026-12-11T17:23:21.040154+00:00; role: source/user-supplied; SHA-256: `3ea6d3c99cdb2f3d27ecff7ef9603a0ef4d2e74ee72310106f901489a9859059`.
- Sheets:
  - `Summary`: 26 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Screening Inventory`: 258 x 14 cells; detected data records=257; unique IDs=257; duplicate IDs=0; URLs=257; unique URLs=257; duplicate URLs=0.
  - `Screening Protocol`: 12 x 2 cells; detected data records=0; unique IDs=0; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 1 Review`: 21 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 2 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 3 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 4 Review`: 23 x 7 cells; detected data records=20; unique IDs=20; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.
  - `Batch 5 Review`: 19 x 8 cells; detected data records=16; unique IDs=16; duplicate IDs=0; URLs=0; unique URLs=0; duplicate URLs=0.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_Exact_Conference_Template.docx`

- Format: DOCX; size: 730,511 bytes; modified UTC: 2026-12-17T06:02:07.367336+00:00; role: source/user-supplied; SHA-256: `ef35648decb19d5bdf90af08a3af84f9d4d0821306d3a0f9532c8a4d5984ed77`.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_Final_Reviewed.docx`

- Format: DOCX; size: 722,041 bytes; modified UTC: 2026-12-17T06:11:44.692621+00:00; role: source/user-supplied; SHA-256: `0aba0de7378bd5475df38752f99fffa43e58888b8fb7fcd398c5d0e42a5af56e`.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_Final_Revised.pdf`

- Format: PDF; size: 334,508 bytes; modified UTC: 2026-12-12T09:57:53.843788+00:00; role: source/user-supplied; SHA-256: `80b91333ef510a0b575e974f778ae1f22b1da15858ed827a50a69a96c445a96f`.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_IEEE_A4_Formatted (1).pdf`

- Format: PDF; size: 324,955 bytes; modified UTC: 2026-12-12T09:39:38.518095+00:00; role: source/user-supplied; SHA-256: `b5d88d864535f61cfa39f83c1ab315e100dd5078d321781d680a175ebe48715c`.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_IEEE_A4_Formatted.pdf`

- Format: PDF; size: 324,955 bytes; modified UTC: 2026-12-12T09:37:06.739466+00:00; role: source/user-supplied; SHA-256: `b5d88d864535f61cfa39f83c1ab315e100dd5078d321781d680a175ebe48715c`.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_IEEE_A4_Template_Formatted.pdf`

- Format: PDF; size: 414,743 bytes; modified UTC: 2026-12-17T05:53:22.377298+00:00; role: source/user-supplied; SHA-256: `0a66f6574b6f3c47a5fe07f093a03a996a8146f378e87117f67118392fa56ce7`.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_Revision12_Results_Updated.pdf`

- Format: PDF; size: 406,140 bytes; modified UTC: 2026-12-17T03:33:23.651963+00:00; role: source/user-supplied; SHA-256: `f9e27102b2911a68bc1a11eb63f56de0ee9e6b9b7009412984a89abb7d0b5ceb`.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_Revision15_Proper_References (1).pdf`

- Format: PDF; size: 406,556 bytes; modified UTC: 2026-12-17T04:36:54.473689+00:00; role: source/user-supplied; SHA-256: `799bd66002fc80641320344aa958ae4dc0186e4bd8b9ea48b2d6ea7e14ca0376`.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_Revision15_Proper_References.pdf`

- Format: PDF; size: 406,556 bytes; modified UTC: 2026-12-17T04:36:37.559226+00:00; role: source/user-supplied; SHA-256: `799bd66002fc80641320344aa958ae4dc0186e4bd8b9ea48b2d6ea7e14ca0376`.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_Revision17_Dataset_Baselines_Addressed.docx`

- Format: DOCX; size: 729,833 bytes; modified UTC: 2026-12-17T05:31:38.958325+00:00; role: source/user-supplied; SHA-256: `959de384aea1d2a0342899238d56eac14eb69b1cc073a77e8c78a90350bc2a8e`.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_Revision3.pdf`

- Format: PDF; size: 362,068 bytes; modified UTC: 2026-12-12T14:09:27.885501+00:00; role: source/user-supplied; SHA-256: `8976d798ea5dba3477e62e144ec63b0c535d60aa468fa10ede826e32bee38c3f`.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_Revision3_MethodologyVerified.docx`

- Format: DOCX; size: 341,601 bytes; modified UTC: 2026-12-12T14:09:19.877018+00:00; role: source/user-supplied; SHA-256: `7129548ed3742ac77550c8c08f1f230d73be0aa433bb26b96bc5a7bd3ed7f37f`.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_Revision4_Steps1-3_Updated.docx`

- Format: DOCX; size: 342,903 bytes; modified UTC: 2026-12-12T16:33:17.290571+00:00; role: source/user-supplied; SHA-256: `a4b91046b1a9101592468a45cb8bc6e7d1a0cafd6c71944a7a9e09ee26faeda7`.

### `C:/Users/Deepan B/Downloads/Tratepra_ICOECA_2027_Revision7_ReferencesCorrected.docx`

- Format: DOCX; size: 386,939 bytes; modified UTC: 2026-12-13T16:51:39.259588+00:00; role: source/user-supplied; SHA-256: `ac1cb3b8d0e6393ee05395301fb0c3e5adc33fa2659151a2274290815d0fd376`.

## Missing expected inputs

- **candidate_corpus(1).csv: missing.** Not found in repository or Downloads; do not rename/substitute the original `candidate_corpus.csv` as if it were this file.
- **Google Trends original CSV/XLSX: missing.** Not found in repository, Downloads, or the expected evaluation/multisource/data/google_trends_india_2025_2026.csv path.

## Dataset relationships and manuscript selection

- `candidate_corpus.csv`, `candidate_article_content.csv`, and `evaluation_candidates.csv` each represent the same 257 document IDs (verified exact ID set equality); they are corpus, retrieval-status derivative, and screening derivative, respectively, not separate samples.
- The five batch workbooks are cumulative snapshots containing the same full Screening Inventory; they are not five independent 257-record datasets. Batch review sheets partition the high-priority records.
- The consolidated high-priority sheet contains 96 unique records (48 preliminary Include, 40 Needs full-text review, 8 preliminary Exclude). These are title/RSS-stage decisions, not final human labels.
- The separate `backend/evaluation_data/corpus.csv` is the 190-document Dataset B experiment and must not be merged with the 257 candidate corpus.
- Latest substantive manuscript by modification time: `C:\Users\Deepan B\Downloads\Tratepra_ICOECA_2027_Final_Reviewed.docx`. Selection is based on timestamp and its substantive title/section/table content; older alternatives are inventoried individually above.
- Latest ICOECA DOCX in Downloads compared here against Revision 17 and the earlier formatted copy; it contains six Word tables and three embedded media items. Revision17 and formatted copies are older. The final output will be a new DOCX; all inputs remain unchanged.

## Source interpretation limits

RSS titles/descriptions are snippets, not full article text. The existing article-content CSV contains no non-empty article body for any of the 257 records. Empty cells in original exports remain missing and are not imputed.
