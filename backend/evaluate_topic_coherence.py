
import os
import json
import itertools
import numpy as np
import pandas as pd

from sklearn.feature_extraction.text import CountVectorizer

BASE = "evaluation_data"
RESULTS = os.path.join(BASE, "bertopic_results")

# Load the same corpus and BERTopic keywords
corpus = pd.read_csv(
    os.path.join(BASE, "corpus.csv"),
    encoding="utf-8-sig"
)

with open(
    os.path.join(RESULTS, "topic_terms.json"),
    encoding="utf-8"
) as f:
    topic_terms = json.load(f)

texts = corpus["normalized_text"].fillna("").astype(str).tolist()

# Document-level binary term occurrence
vectorizer = CountVectorizer(
    stop_words="english",
    ngram_range=(1, 3),
    binary=True,
    min_df=1
)

X = vectorizer.fit_transform(texts)
vocabulary = set(vectorizer.get_feature_names_out())

N = X.shape[0]

# Calculate document frequencies
document_frequency = np.asarray(X.sum(axis=0)).ravel()
word_to_index = vectorizer.vocabulary_

results = []

for topic_id, terms in topic_terms.items():

    # Keep only terms actually found in the corpus
    valid_terms = [
        term.lower().strip()
        for term in terms
        if term.lower().strip() in vocabulary
    ]

    pair_scores = []
    zero_cooccurrence_pairs = 0
    skipped_terms = len(terms) - len(valid_terms)

    for w1, w2 in itertools.combinations(valid_terms, 2):

        i = word_to_index[w1]
        j = word_to_index[w2]

        df_i = document_frequency[i]
        df_j = document_frequency[j]

        cooccurrence = int(
            X[:, i].multiply(X[:, j]).sum()
        )

        if cooccurrence == 0:
            zero_cooccurrence_pairs += 1
            pair_scores.append(-1.0)
            continue

        p_i = df_i / N
        p_j = df_j / N
        p_ij = cooccurrence / N

        pmi = np.log(p_ij / (p_i * p_j))
        npmi = pmi / (-np.log(p_ij))

        pair_scores.append(float(npmi))

    coherence = (
        float(np.mean(pair_scores))
        if pair_scores else None
    )

    results.append({
        "topic_id": int(topic_id),
        "keyword_count": len(terms),
        "matched_keywords": len(valid_terms),
        "skipped_keywords": skipped_terms,
        "evaluated_pairs": len(pair_scores),
        "zero_cooccurrence_pairs": zero_cooccurrence_pairs,
        "document_npmi": round(coherence, 4)
        if coherence is not None else None
    })

result_df = pd.DataFrame(results)

valid_scores = result_df["document_npmi"].dropna()

summary = {
    "experiment": "Document-level NPMI coherence diagnostic",
    "documents": N,
    "topics_evaluated": len(results),
    "topics_with_valid_scores": int(len(valid_scores)),
    "mean_topic_npmi": round(float(valid_scores.mean()), 4)
    if len(valid_scores) else None,
    "median_topic_npmi": round(float(valid_scores.median()), 4)
    if len(valid_scores) else None,
    "method": (
        "Mean pairwise normalized PMI based on document-level "
        "co-occurrence of topic keywords"
    ),
    "interpretation_note": (
        "This is a document-level NPMI diagnostic, not canonical "
        "sliding-window NPMI or Gensim C_v coherence."
    )
}

result_df.to_csv(
    os.path.join(RESULTS, "coherence_by_topic.csv"),
    index=False,
    encoding="utf-8-sig"
)

with open(
    os.path.join(RESULTS, "coherence_results.json"),
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        {"summary": summary, "topics": results},
        f,
        indent=2
    )

print("\nCOHERENCE SUMMARY")
print(json.dumps(summary, indent=2))

print("\nCOHERENCE BY TOPIC")
print(result_df.to_string(index=False))

print("\nSaved results to:", os.path.abspath(RESULTS))
