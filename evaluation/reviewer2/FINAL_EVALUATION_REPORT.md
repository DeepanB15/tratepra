# Final evaluation report

## A. Experiment information

The evaluated experiment is the offline BERTopic run in `backend/evaluation_data/bertopic_results/`, matched to `backend/evaluation_data/corpus.csv` by document ID. It contains 190 Google News records collected from 2026-10-23T07:00:00+00:00 to 2026-11-20T04:52:28+00:00. Saved embeddings are 384-dimensional `sentence-transformers/all-MiniLM-L6-v2`; preprocessing input was `normalized_text`. The run reports 16 non-noise topics and 37 noise assignments. No serialized model checkpoint was found. Evaluation date: 2026-12-17.

## B. Data validation results

Corpus count: 190; unique document IDs: 190; duplicate IDs: 0; duplicated normalized documents: 0. Missing title, description, normalized text: 0, 0, 0. Saved assignments align by document ID; invalid topic IDs: []. Noise is 37/190 (19.47%). The reviewed workbook contains 3 free-text topic labels and 3 topic-match judgments; none are standardized AI relevance labels.

| Topic ID | Documents |
|---|---|
| -1 | 37 |
| 0 | 24 |
| 1 | 17 |
| 2 | 14 |
| 3 | 13 |
| 4 | 11 |
| 5 | 9 |
| 6 | 9 |
| 7 | 8 |
| 8 | 8 |
| 9 | 6 |
| 10 | 6 |
| 11 | 6 |
| 12 | 6 |
| 13 | 6 |
| 14 | 5 |
| 15 | 5 |

## C. Classification results

**NOT AVAILABLE.** Accuracy, precision, recall, F1, specificity, balanced accuracy, class support, and confusion matrix are not estimable. BERTopic cluster IDs do not encode relevance; no genuine per-document relevance prediction file was found. The three `human_relevant` entries mean cluster-match judgment according to the workbook's own instructions, not AI relevance. Thus there are 0 evaluated pairs and 190 missing relevance predictions/labels.

## D. Clustering results

ARI, NMI, homogeneity, completeness, and V-measure are **PENDING HUMAN INPUT**: 0/190 valid independently assigned human topic categories were found. No mapping is learned. Topic -1 remains a valid noise partition for future direct partition metrics, with 37 records.

## E. Topic coherence results

Across 16 non-noise topics, mean C_v=0.433423; across 16 topics, mean Gensim sliding-window NPMI=-0.243980 (window size 10). The original document-level algorithm recomputes to -0.2757, matching the saved historical value -0.2757. The estimators differ in co-occurrence unit/window and zero-pair handling, so the distinct scores are reported without substitution. Per-topic results are in `outputs/topic_coherence_per_topic.csv`.

## F. Human evaluation reliability

No independent completed reviewers were discovered. Agreement percentage, Cohen's kappa, and Fleiss' kappa are pending. A separate deterministic rule-based diagnostic labels itself automated and every case remains pending review; it is not human evaluation.

## G. Limitations

The corpus is a single Google News batch of 190 RSS-only records; no longitudinal sample supports temporal generalization. Human labels are missing, so supervised classification and human-grounded cluster metrics cannot be reported. Thirty-seven documents are noise. The requested consolidated 60-document workbook was not found. No independently validated early-detection lead time, prospective outcome, or comparative baseline test supports a predictive early-detection claim. The saved model checkpoint is also unavailable.

## H. Evaluation completion status

| Requirement | Status |
|---|---|
| Data integrity | Fully addressed |
| Classification metrics | Blocked by missing predictions and relevance labels |
| ARI/NMI and related clustering metrics | Pending standardized human annotation |
| C_v and sliding-window NPMI | Fully addressed; 16 valid topics |
| Historical document-level NPMI comparison | Recomputed using original source algorithm |
| Inter-annotator reliability | Pending second reviewer |
| Human templates and protocol | Fully addressed |
