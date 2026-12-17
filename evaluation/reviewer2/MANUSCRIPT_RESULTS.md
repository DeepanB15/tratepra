# Manuscript-ready results (IEEE style)

## Dataset and evaluation methodology

The evaluation used the saved offline BERTopic experiment comprising 190 Google News records and 384-dimensional embeddings from `sentence-transformers/all-MiniLM-L6-v2`. Documents were matched by unique document identifiers. The snapshot spans 2026-10-23T07:00:00+00:00 to 2026-11-20T04:52:28+00:00; it contains 16 non-noise clusters and 37 noise assignments. The experiment is a single-batch descriptive analysis and does not measure prospective trend prediction or early-detection lead time.

## Human annotation procedure

The human-reviewed workbook contains three human-reviewed noise rows with free-text topic labels and topic-match judgments. Those entries do not provide a standardized human taxonomy or AI relevance labels. The specifically named consolidated 60-document workbook was not present in the project. A standardized annotation template was prepared while preserving the three observed topic descriptions and notes; model predictions were not copied into human label fields.

## Classification performance

Classification performance is not reported because the experiment artifacts contain no genuine per-document AI-trend relevance predictions or AI relevance gold labels. The workbook's three `human_relevant` judgments concern cluster fit, not AI relevance. BERTopic cluster assignments are unsupervised identifiers and cannot serve as relevance predictions. Accuracy, precision, recall, F1-score, specificity, balanced accuracy, and a confusion matrix are therefore unavailable (0 paired evaluations).

## Clustering evaluation

ARI, NMI, homogeneity, completeness, and V-measure remain pending standardized human topic-category annotation. Three human topic descriptions exist, all on noise records, but are free text and not a reusable taxonomy; therefore these quantities could not be estimated validly.

## Topic coherence

Using the original 190-document normalized corpus and the saved BERTopic terms, mean C_v was 0.4334 (16 non-noise topics; Gensim window size 110) and mean sliding-window NPMI was -0.2440 (16 topics; window size 10). The original document-level NPMI algorithm was independently rerun and reproduced the historical mean of -0.2757. The historical and sliding-window NPMI values are not interchangeable: the first uses document-level co-occurrence with zero co-occurrences set to -1, while the latter uses Gensim's 10-token sliding window. The per-topic values are available in `outputs/topic_coherence_per_topic.csv`.

## Inter-annotator reliability

No independently completed labels by multiple reviewers were identified. Percentage agreement and kappa statistics are pending a second reviewer independently annotating shared records.

## Limitations

The analysis is limited to a single 190-record Google News batch, including 37 BERTopic noise assignments. Missing human labels prevent classification and human-grounded clustering evaluation. The data do not establish longitudinal trend emergence, lead time, or predictive superiority. These results alone are insufficient to substantiate a revised conference submission's requested classification and human-validation claims; those claims require completed human annotation, independent review, and a genuine relevance-prediction output.
