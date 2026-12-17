# Project inventory

Inventory captured before adding evaluation code, 2026-12-17. This describes the files currently present; it does not alter source datasets, annotations, or model artifacts.

## Candidate original experiment

The strongest match for the requested 190-record BERTopic experiment is `backend/evaluation_data/corpus.csv` (190 rows) together with `backend/evaluation_data/embeddings.npz` (190 embeddings, 384 dimensions) and `backend/evaluation_data/bertopic_results/topic_assignments.csv` (190 document assignments). `backend/evaluation_data/export_report.json` records 190 database/export documents, Google News as the source, dates 2026-10-23 through 2026-11-20, and the `sentence-transformers/all-MiniLM-L6-v2` embedding model. `backend/evaluation_data/bertopic_results/experiment_report.json` records 16 non-noise topics and 37 noise records (-1).

The fitting entry point is `backend/run_offline_bertopic.py`; it invokes `backend/app/intelligence/topic_model.py`'s `fit_topics` using the aligned stored embeddings and `normalized_text`. The model implementation defines seeded UMAP/HDBSCAN/BERTopic c-TF-IDF, random state 42, UMAP cosine metric and HDBSCAN EOM selection; vectorizer English stop words and 1-2 grams. It saves document assignments, topic terms, topic info, and the experiment report. No serialized BERTopic checkpoint is present in the discovered files. The embeddings are available; BERTopic topic probabilities are available in the assignments CSV. The document table supplies IDs, title, description, normalized text, source, dates, URL, hashes, and embedding metadata.

## Discovered evaluation and annotation artifacts

- `backend/evaluation_data/bertopic_results/topic_assignments.csv`: 190 rows; columns `document_id`, `source`, `title`, `published_at`, `topic_id`, `topic_probability`.
- `backend/evaluation_data/bertopic_results/topic_info.csv` and `topic_terms.json`: saved topic representations.
- `backend/evaluation_data/bertopic_results/coherence_by_topic.csv` and `coherence_results.json`: prior document-level NPMI diagnostic. Its report explicitly says it is not canonical sliding-window NPMI or Gensim C_v. The recorded mean is -0.2757 and can be described only as this historical diagnostic if reproduced/verified.
- `backend/evaluation_data/bertopic_results/human_topic_validation.csv`: 190 rows, but all `human_topic_label`, `human_relevant`, and `human_notes` cells are blank. It is a model output merged with empty human validation columns, not completed annotation.
- `backend/evaluation_data/bertopic_results/independent_validation_results.csv/.xlsx` and `independent_validation_report.json`: an independent subject/keyword validation artifact, to inspect for actual human review status before using it. It is not presumed to be a relevance gold standard or independent multi-reviewer annotation.
- `Tratepra_Human_Topic_Validation_Workbook.xlsx` sheets: `Annotate` (190x19; source/model fields plus three blank human fields) and `Instructions` (10x2). `Tratepra_Human_Reviewed_Annotations.xlsx` and `Tratepra_AI_Assisted_Annotations.xlsx` each have `Annotate` (190x22) and `Instructions` (11x2). The reviewed workbook has three rows filled in human fields; its guide defines `human_relevant` as cluster-match judgment and says noise records must be marked no. These three rows all have topic -1, so they are not AI-trend relevance labels and their short free-text topics are not a standardized taxonomy. The AI-assisted workbook contains suggestion fields but no completed human labels. The separate `independent_validation_results.xlsx` has `Annotate` (190x22), `Instructions` (11x4), `IndependentValidation` (190x38), and `ValidationReport` (22x3); its report identifies a deterministic phrase-rule diagnostic, not human review, and all 190 reviews are pending. The requested exact workbook `Tratepra_60_Document_Human_Reviewed_Consolidated.xlsx` was not found.
- Additional related candidate screening workbooks and CSVs are under `research/evaluation/`; they are not substituted for the 190-record corpus.

## Counts, columns, and missing inputs

Corpus count is 190, matching the expected size. It has 13 columns: `document_id`, `source`, `title`, `description`, `normalized_text`, `published_at`, `collected_at`, `article_status`, `article_method`, `content_hash`, `embedding_model`, `embedding_text_hash`, `url`. Topic assignments have 190 rows and include a topic ID and probability. The experiment report states 16 assigned topics, 37 noise documents, and no saved model checkpoint.

The exact requested consolidated 60-document workbook has not been located. Three reviewed noise cases exist but are unsuitable for AI relevance classification or standardized cluster comparison. Completed human relevance labels, an independently reviewed categorical topic taxonomy, multiple independent reviewer labels, and a document-level relevance prediction output have not been established. Classification metrics must remain unavailable absent predictions and labels. Clustering metrics must remain pending without standardized human categories. Inter-annotator agreement must remain pending absent independent annotations.

## Compatibility and integrity notes

The corpus and topic assignments are the same 190-document experiment; validation confirmed exact ID alignment and topic counts. The historical `coherence_results.json` labels its NPMI method as document-level and noncanonical for standard Gensim coherence. No serialized BERTopic model checkpoint is present. After the reviewer 2 evaluation dependencies were installed in the active Python 3.12 interpreter, Gensim 4.4.0 and scikit-learn 1.5.2 were verified and used to recompute the coherence outputs. Pillow is available; matplotlib and seaborn are not required by the coherence calculation. The project has existing pending user changes in `docs/phase-1/TREND_QUALITY_REPORT.generated.md` and untracked diagnostic scripts; these are outside this evaluation and must be preserved.

## Exact experiment to be evaluated

The evaluation target is the offline Tratepra BERTopic run over the 190 rows in `backend/evaluation_data/corpus.csv`, fit with the corresponding 384-dimensional stored MiniLM embeddings and saved attributions in `backend/evaluation_data/bertopic_results/`. No other research or screening dataset will be substituted. Actual annotation workbook contents and independent validation status will be recorded in the subsequent validation outputs before metrics are selected.
