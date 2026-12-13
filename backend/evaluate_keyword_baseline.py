
import os
import json
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer, ENGLISH_STOP_WORDS

BASE = "evaluation_data"
OUT = os.path.join(BASE, "bertopic_results")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(
    os.path.join(BASE, "corpus.csv"),
    encoding="utf-8-sig"
)

texts = df["normalized_text"].fillna("").astype(str).tolist()

vectorizer = CountVectorizer(
    stop_words="english",
    ngram_range=(1, 2),
    min_df=2,
    max_df=0.90
)

X = vectorizer.fit_transform(texts)
terms = vectorizer.get_feature_names_out()
counts = X.sum(axis=0).A1

results = pd.DataFrame({
    "keyword": terms,
    "document_frequency": counts
})

results = results.sort_values(
    "document_frequency",
    ascending=False
)

results["document_frequency_percent"] = (
    results["document_frequency"] / len(df) * 100
).round(2)

results.to_csv(
    os.path.join(OUT, "keyword_frequency_baseline.csv"),
    index=False,
    encoding="utf-8-sig"
)

summary = {
    "method": "Keyword-frequency baseline",
    "documents": len(df),
    "unique_terms": len(terms),
    "ngram_range": [1, 2],
    "minimum_document_frequency": 2,
    "maximum_document_frequency_ratio": 0.90,
    "top_20_keywords": results.head(20).to_dict("records")
}

with open(
    os.path.join(OUT, "keyword_baseline_report.json"),
    "w",
    encoding="utf-8"
) as f:
    json.dump(summary, f, indent=2)

print("\nTOP 20 KEYWORDS")
print(results.head(20).to_string(index=False))

print("\nSaved keyword baseline results.")
