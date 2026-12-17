# Evaluation protocol

## Objective and units

The target is the saved offline BERTopic experiment on the 190 records in `backend/evaluation_data/corpus.csv`; assignments are joined by `document_id`. There are two distinct questions: (A) whether each source record is relevant to AI trends, which requires a genuine relevance prediction and an independent human relevance label; and (B) whether BERTopic clusters group semantically similar records, which requires independent standardized human topic categories. Topic IDs are cluster identifiers and cannot be used as relevance predictions.

## Human labels

Relevance: **Relevant** means the record materially concerns AI/ML technology, application, governance, impacts, or research; **Not relevant** means AI is incidental or absent; **Uncertain** means title/description evidence is insufficient or conflicting. Topic category uses the reusable taxonomy in `ANNOTATION_GUIDELINES.md` and must be assigned from document content without copying BERTopic labels. Cluster match is a separate reviewer judgment of whether the document fits its assigned topic, with **Not applicable** for noise (-1) or when no defensible judgment can be made.

Uncertain labels are never silently converted to either class. Report their count and exclude them from the corresponding categorical metric with explicit coverage. Missing labels remain pending, not negative. The current discovered human worksheet has no completed human labels, so classification and supervised cluster comparison cannot currently be calculated.

## Noise and clustering

Topic -1 is BERTopic's noise assignment. For ARI, NMI, homogeneity, completeness, and V-measure, retain -1 as one model partition cluster and report its size. Also report coverage and interpret results with noise visible. For the separate cluster-to-class mapping, learn majority mappings only on a designated reference/training subset and evaluate on held-out labels; do not fit mappings on test labels. No mapping is currently possible because validated human categories are absent.

## Metrics and validation design

Classification metrics require paired model relevance predictions and human relevance labels. They will not be inferred from cluster IDs, keywords, cluster-match judgments, or the rule-based diagnostic. If a classifier is later built using these labels, use stratified validation only where class counts support it, fixing and documenting the seed; training-set scores are not test results. No train/test split applies to descriptive unsupervised partition metrics ARI/NMI when labels are independently assigned, but mapping-based accuracy requires held-out data.

ARI and NMI compare partitions directly. Homogeneity, completeness, and V-measure follow the same matched records and label policy. Topic coherence uses the saved original BERTopic topic terms and the same 190-document corpus. The already stored document-level pairwise NPMI is identified as a historical diagnostic, not canonical sliding-window NPMI. C_v requires Gensim and is pending in this environment.

Human reliability uses only independent reviewers labeling the same records and dimension. Cohen's kappa is appropriate for two reviewers; Fleiss' kappa for three or more where the design supports it. One consolidated annotation, model-versus-human comparison, or duplicated rows cannot establish inter-annotator agreement.

## Limitations

The dataset is a single Google News snapshot from 2026-10-23 through 2026-11-20, with 190 RSS-only records. It provides no longitudinal evidence of early-detection lead time. No independently validated temporal onset or prospective prediction target is present. Current missing human annotations preclude classification and human-grounded cluster metrics. Noise accounts for 37/190 assignments and must be interpreted explicitly.
