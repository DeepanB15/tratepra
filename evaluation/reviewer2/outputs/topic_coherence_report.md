# Topic coherence

**Status: COMPLETED.** The computation used the original 190-document corpus and the original 16 non-noise BERTopic representations. The topic terms were read from `topic_terms.json` and checked against `topic_info.csv`; no terms were invented or regenerated. Noise topic -1 was excluded from topic-word coherence, as it has no topic representation.

| Measure | Valid topics | Mean |
|---|---:|---:|
| Gensim C_v (window=110) | 16 | 0.433423 |
| Gensim NPMI (sliding window=10) | 16 | -0.243980 |

The Gensim corpus is the original `normalized_text`, lowercased and tokenized with the Unicode `\w\w+` pattern. Original multiword top terms are inserted as phrase tokens only when an exact word-boundary occurrence exists. A Gensim `Dictionary` is built from these tokenized documents. Terms absent from the dictionary are counted per topic and omitted from that topic's coherence term set; all 16 topics retained at least two terms. C_v uses Gensim's C_v estimator with an explicit 110-token window. NPMI uses `c_npmi` with a 10-token sliding window. Topic means are an unweighted arithmetic mean.

## Historical comparison

The historical document-level NPMI mean was -0.2757; independently rerunning its original CountVectorizer algorithm on this corpus and the original topic terms yields -0.2757 (match=True). The Gensim sliding-window NPMI mean is -0.2440, a difference of +0.0317. The values differ because the historical method measures document-level co-occurrence and assigns -1 to zero-co-occurrence pairs, whereas Gensim NPMI uses sliding-window co-occurrence. They are not interchangeable and were not forced to match.

Per-topic values, word coverage, representation checks, and historical recomputation are in `topic_coherence_per_topic.csv`.

| Topic | Documents | C_v | NPMI (window=10) |
|---|---|---|---|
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
