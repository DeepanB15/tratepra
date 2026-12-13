
import os
import json
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer

BASE = "evaluation_data"
OUT = os.path.join(BASE, "bertopic_results")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(
    os.path.join(BASE, "corpus.csv"),
    encoding="utf-8-sig"
)

df["published_at"] = pd.to_datetime(
    df["published_at"], utc=True
)

df["text"] = df["normalized_text"].fillna("").astype(str)

# Weekly publication periods, aligned to Monday-Sunday
df["week"] = (
    df["published_at"]
    .dt.tz_localize(None)
    .dt.to_period("W-SUN")
)

vectorizer = CountVectorizer(
    stop_words="english",
    ngram_range=(1, 2),
    min_df=2,
    max_df=0.90,
    binary=True
)

X = vectorizer.fit_transform(df["text"])
terms = vectorizer.get_feature_names_out()

term_df = pd.DataFrame(
    X.toarray(),
    columns=terms
)

term_df["week"] = df["week"].astype(str).to_numpy()

weekly = term_df.groupby("week").sum()
weekly_docs = df.groupby(df["week"].astype(str)).size()

weeks = sorted(weekly.index)

if len(weeks) < 2:
    raise ValueError("Insufficient weekly periods.")

baseline_weeks = weeks[:-1]
latest_week = weeks[-1]

baseline_docs = int(weekly_docs.loc[baseline_weeks].sum())
latest_docs = int(weekly_docs.loc[latest_week])

baseline_counts = weekly.loc[baseline_weeks].sum()
latest_counts = weekly.loc[latest_week]

# Compare document prevalence, not raw term counts.
# Additive smoothing prevents division by zero.
alpha = 0.5

baseline_rate = (
    baseline_counts + alpha
) / (
    baseline_docs + 2 * alpha
)

latest_rate = (
    latest_counts + alpha
) / (
    latest_docs + 2 * alpha
)

rate_ratio = latest_rate / baseline_rate
log2_ratio = np.log2(rate_ratio)

results = pd.DataFrame({
    "keyword": terms,
    "baseline_documents": baseline_counts.values,
    "latest_week_documents": latest_counts.values,
    "baseline_document_rate": baseline_rate.values,
    "latest_document_rate": latest_rate.values,
    "rate_ratio": rate_ratio.values,
    "log2_rate_ratio": log2_ratio.values
})

# Require at least 2 occurrences in the latest period.
results = results[
    results["latest_week_documents"] >= 2
].copy()

results["rate_ratio"] = results["rate_ratio"].round(3)
results["log2_rate_ratio"] = results["log2_rate_ratio"].round(3)

results = results.sort_values(
    "log2_rate_ratio",
    ascending=False
)

results.to_csv(
    os.path.join(OUT, "burst_baseline.csv"),
    index=False,
    encoding="utf-8-sig"
)

report = {
    "experiment": "Exploratory publication-frequency burst baseline",
    "total_documents": len(df),
    "weekly_periods": weeks,
    "baseline_periods": baseline_weeks,
    "latest_period": latest_week,
    "baseline_documents": baseline_docs,
    "latest_period_documents": latest_docs,
    "smoothing_alpha": alpha,
    "comparison": "Document prevalence, latest week versus previous weeks",
    "collection_limitation": (
        "All documents were collected on 20 November 2026. "
        "Results are exploratory and cannot establish real-time trend growth."
    ),
    "top_increases": results.head(20).to_dict("records")
}

with open(
    os.path.join(OUT, "burst_baseline_report.json"),
    "w",
    encoding="utf-8"
) as f:
    json.dump(report, f, indent=2)

print("\nWEEKLY DOCUMENT COUNTS")
print(weekly_docs.to_string())

print("\nTOP 20 KEYWORD INCREASES")
print(results.head(20).to_string(index=False))

print("\nSaved burst baseline results.")
