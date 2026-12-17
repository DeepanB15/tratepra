# Tratepra topic-model comparison

- Corpus records: 190
- Usable records for LDA/NMF: 190
- LDA/NMF topic count: 16
- Models: existing BERTopic, LDA, NMF
- Metrics: C_v, sliding-window NPMI, topic diversity, assignment coverage, runtime

## Results

```text
           method  n_topics  documents_in_fit  documents_assigned  assignment_coverage_pct  noise_documents  coherence_topics_valid      c_v  sliding_window_npmi  topic_diversity  fit_seconds                                                            notes
BERTopic_existing        16               190                 153                  80.5263               37                      16 0.433423            -0.243054          0.75625          NaN Existing saved assignments/terms; noise excluded from coherence.
              LDA        16               190                 190                 100.0000                0                      16 0.356007            -0.080207          0.56250       1.0481  Unsupervised fit on same usable documents; fixed k=16; seed=42.
              NMF        16               190                 190                 100.0000                0                      16 0.583130             0.114940          0.81250       0.0207  Unsupervised fit on same usable documents; fixed k=16; seed=42.
```

## Interpretation limits

- This is an exploratory unsupervised topic-quality comparison.
- It does not measure trend-detection accuracy, precision, recall, F1, or early-detection lead time.
- BERTopic noise documents are not assigned to a topic; LDA and NMF assign every usable document.
- The corpus was collected in one batch; publication-week counts are not a longitudinal trend benchmark.
- A fair predictive comparison requires a longitudinal time split and independent human topic/relevance labels.
