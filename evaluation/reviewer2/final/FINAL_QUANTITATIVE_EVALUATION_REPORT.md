# Final quantitative evaluation report

## Executive summary

The original 190-record BERTopic experiment was validated: 153 documents have topic assignments, 37 are noise (-1), and there are 16 non-noise topics. The exact requested consolidated 60-document filename was not found. A differently named 60-document stratified workbook was recovered in Downloads; all 60 IDs match the corpus, but all annotation fields are blank. Three human-reviewed rows exist in a separate 190-row workbook; they are topic/cluster-match judgments on noise records, not AI relevance labels or a standardized taxonomy.

Topic coherence is complete: mean C_v=0.433423 and mean sliding-window NPMI=-0.243980, each over 16 topics. The historical document-level NPMI was independently reproduced at -0.2757. No valid classification, ARI/NMI or inter-annotator metric is available from current human evidence.

## Dataset and annotation recovery

The corpus `backend/evaluation_data/corpus.csv` contains 190 unique document IDs. Saved assignments align by exact ID. Dataset records are 2026-10-23 through 2026-11-20. Noise was not treated as an ordinary topic representation in coherence. For clustering, no metrics were calculated; thus no human label was silently used for or against noise.

The exact requested workbook `Tratepra_60_Document_Human_Reviewed_Consolidated.xlsx` was not recovered. The candidate `Tratepra_60_Document_Stratified_Human_Annotation.xlsx` (`Human_Annotation`) has 60 records, 60 exact ID matches, 0 unmatched IDs and 0 duplicate IDs. Its `human_topic_label`, `document_relevant_to_AI_trends`, `cluster_match`, and `human_notes` fields are all blank. The `Sample_Distribution` sheet documents its stratification across 17 strata. The project 190-row human-reviewed workbook has 3 rows with any human field populated; all three concern noise records. No conflicting completed labels were found. Full reconciliation is in `annotation_reconciliation.csv`.

AI-assisted suggestions are present for 190 rows (distribution: 95 yes, 92 no, 3 uncertain) but all 190 are marked pending review. They are not accepted as ground truth or treated as the framework's validated relevance predictions. The separate phrase-rule diagnostic is also automated, not human review.

## Classification metrics

**NOT COMPUTABLE.** There are no human AI-trend relevance ground-truth labels and no genuine saved framework relevance predictions. The 3 `human_relevant=no` values mean cluster-match judgment under the source workbook instructions, including a forced `no` for noise; they cannot be used as document relevance labels. TP/TN/FP/FN, accuracy, precision, recall and F1 are null.

## Clustering metrics

**PENDING HUMAN INPUT.** Three completed free-text human topic labels are present, all assigned to noise, but they are not a reusable standardized taxonomy. The 60-row stratified workbook has zero human labels. ARI and NMI are therefore null; cluster-match yes/no judgments do not supply categorical human topic classes.

## Inter-annotator agreement

**PENDING HUMAN INPUT.** No independent second reviewer or reviewer IDs were found. The three single-reviewer records cannot establish agreement. `second_reviewer_30_documents.xlsx` contains 30 records stratified across all 16 topics and noise, selected from the existing 60-record sample; prior reviewed IDs were excluded. `second_reviewer_sample_mapping.csv` records IDs, strata and the deterministic sampling procedure. The reviewer workbook contains no first-reviewer answers; it shows machine IDs/keywords only for the cluster-match task.

## Topic coherence

The original saved top words for all 16 non-noise topics were used and checked against `topic_info.csv`. The original 190 normalized texts were used; topic IDs and assignments align. Gensim 4.4.0 C_v used window 110 (mean 0.433423); Gensim c_npmi used a 10-token sliding window (mean -0.243980). Both means are unweighted over 16 valid topics. The historical document-level score -0.2757 was reproduced exactly. Its document co-occurrence/-1-zero-pair method differs from the Gensim sliding-window estimator; the difference (+0.0317) is not an inconsistency.

| Topic | Documents | C_v | Gensim NPMI (window=10) |
|---:|---:|---:|---:|
| 0 | 24 | 0.404073 | -0.252725 |
| 1 | 17 | 0.312635 | -0.112477 |
| 2 | 14 | 0.446341 | -0.200181 |
| 3 | 13 | 0.545785 | -0.517920 |
| 4 | 11 | 0.516144 | -0.235464 |
| 5 | 9 | 0.405471 | -0.409038 |
| 6 | 9 | 0.563453 | -0.179727 |
| 7 | 8 | 0.407574 | -0.351789 |
| 8 | 8 | 0.620051 | -0.096510 |
| 9 | 6 | 0.351744 | -0.352174 |
| 10 | 6 | 0.516375 | 0.058777 |
| 11 | 6 | 0.379436 | -0.105974 |
| 12 | 6 | 0.427144 | -0.476263 |
| 13 | 6 | 0.375783 | -0.291407 |
| 14 | 5 | 0.499681 | -0.051577 |
| 15 | 5 | 0.163070 | -0.329229 |

## Limitations and safeguards

The 60-row recovered file is an uncompleted template, despite its annotation-oriented filename. The only completed source labels are three non-standardized topic descriptions for noise documents. AI-assisted suggestions and automated phrase-rule diagnostics were not treated as human truth. No same-record train/test classifier evaluation is possible because a relevance classifier and human relevance labels are absent. This is a single corpus batch and supports no validated early-detection lead-time claim.

### Outstanding human inputs

1. Complete the 60-document first-reviewer fields: reusable `human_topic_label`, document-level relevance (Relevant/Not relevant/Uncertain), cluster match (Match/Mismatch/Uncertain; Not applicable for noise), notes and reviewer ID.
2. Independently annotate the same selected 30 documents in `second_reviewer_30_documents.xlsx`; record a distinct reviewer ID. Complete human topic/relevance labels before using the displayed machine topic/keywords for cluster-match judgments. Do not consult first-reviewer labels; none are included in that workbook.
3. To calculate classification metrics, supply genuine framework relevance predictions aligned by document ID and a defensible set of human relevance labels. If no classifier exists, develop/evaluate one with held-out or cross-validation methodology only after labels exist.

## Results by metric

| Metric | Status | Value / missing input |
|---|---|---|
| Accuracy | NOT COMPUTABLE | The 60-row document_relevant_to_AI_trends fields are all blank. The three human_relevant entries in the 190-row workbook are cluster-match judgments (and mandatory no for noise), not relevance ground truth. AI-assisted yes/no/uncertain suggestions are marked pending review and are not a validated framework classifier output. |
| Precision | NOT COMPUTABLE | The 60-row document_relevant_to_AI_trends fields are all blank. The three human_relevant entries in the 190-row workbook are cluster-match judgments (and mandatory no for noise), not relevance ground truth. AI-assisted yes/no/uncertain suggestions are marked pending review and are not a validated framework classifier output. |
| Recall | NOT COMPUTABLE | The 60-row document_relevant_to_AI_trends fields are all blank. The three human_relevant entries in the 190-row workbook are cluster-match judgments (and mandatory no for noise), not relevance ground truth. AI-assisted yes/no/uncertain suggestions are marked pending review and are not a validated framework classifier output. |
| F1 | NOT COMPUTABLE | The 60-row document_relevant_to_AI_trends fields are all blank. The three human_relevant entries in the 190-row workbook are cluster-match judgments (and mandatory no for noise), not relevance ground truth. AI-assisted yes/no/uncertain suggestions are marked pending review and are not a validated framework classifier output. |
| ARI | PENDING HUMAN INPUT | Only three free-text topic labels are completed, all on noise records; they do not form a consistent human taxonomy. The 60-row stratified workbook contains zero labels. Cluster-match judgments cannot substitute for human topic categories. |
| NMI | PENDING HUMAN INPUT | Only three free-text topic labels are completed, all on noise records; they do not form a consistent human taxonomy. The 60-row stratified workbook contains zero labels. Cluster-match judgments cannot substitute for human topic categories. |
| Cohen's kappa | PENDING HUMAN INPUT | No second independent annotation set or reviewer IDs were found. Three records in the human-reviewed workbook are single-reviewer judgments only. |
| C_v mean | COMPLETED | 0.43342252138654225 |
| Gensim NPMI mean (sliding window=10) | COMPLETED | -0.2439798698298809 |
| Historical document-level NPMI mean | COMPLETED | -0.2757 |
