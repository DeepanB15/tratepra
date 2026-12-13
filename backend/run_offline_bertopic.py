
import os
import csv
import json
import numpy as np
import pandas as pd

from app.intelligence.topic_model import fit_topics

DATA_DIR = "evaluation_data"
OUT_DIR = os.path.join(DATA_DIR, "bertopic_results")
os.makedirs(OUT_DIR, exist_ok=True)

# 1. Load exported corpus
corpus_path = os.path.join(DATA_DIR, "corpus.csv")
embedding_path = os.path.join(DATA_DIR, "embeddings.npz")

df = pd.read_csv(corpus_path, encoding="utf-8-sig")

with np.load(embedding_path, allow_pickle=False) as data:
    document_ids = data["document_ids"].astype(str)
    embeddings = data["embeddings"].astype(np.float32)

# 2. Validate corpus and embedding alignment
if len(df) != len(embeddings):
    raise ValueError("Document and embedding counts do not match.")

if not np.array_equal(
    df["document_id"].astype(str).to_numpy(),
    document_ids
):
    raise ValueError("Document IDs and embedding order do not match.")

texts = df["normalized_text"].fillna("").astype(str).tolist()

if len(texts) < 20:
    raise ValueError("Insufficient documents for Tratepra topic modelling.")

if embeddings.shape != (len(texts), 384):
    raise ValueError(f"Unexpected embedding shape: {embeddings.shape}")

print("Corpus:", len(texts))
print("Embedding shape:", embeddings.shape)
print("Running Tratepra BERTopic implementation...")

# 3. Run the existing Tratepra implementation
result = fit_topics(
    texts=texts,
    embeddings=embeddings
)

# 4. Save document-level topic assignments
assignments = df[
    ["document_id", "source", "title", "published_at"]
].copy()

assignments["topic_id"] = result.assignments
assignments["topic_probability"] = result.probabilities

assignments.to_csv(
    os.path.join(OUT_DIR, "topic_assignments.csv"),
    index=False,
    encoding="utf-8-sig"
)

# 5. Save representative topic terms
topic_terms = {
    str(topic_id): terms
    for topic_id, terms in result.topic_terms.items()
}

with open(
    os.path.join(OUT_DIR, "topic_terms.json"),
    "w",
    encoding="utf-8"
) as f:
    json.dump(topic_terms, f, indent=2, ensure_ascii=False)

# 6. Save BERTopic's topic information
topic_info = result.model.get_topic_info()
topic_info.to_csv(
    os.path.join(OUT_DIR, "topic_info.csv"),
    index=False,
    encoding="utf-8-sig"
)

# 7. Calculate descriptive clustering diagnostics
total = len(result.assignments)
noise = result.n_noise
discovered_topics = len(topic_terms)

topic_sizes = assignments[
    assignments["topic_id"] != -1
]["topic_id"].value_counts()

report = {
    "experiment": "Tratepra offline BERTopic evaluation",
    "corpus_documents": total,
    "embedding_dimensions": int(embeddings.shape[1]),
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
    "source": "Google News",
    "topic_count_excluding_noise": discovered_topics,
    "noise_documents": noise,
    "noise_rate_percent": round(noise / total * 100, 2),
    "assigned_documents": total - noise,
    "assigned_rate_percent": round((total - noise) / total * 100, 2),
    "topic_size_min": int(topic_sizes.min()) if len(topic_sizes) else 0,
    "topic_size_max": int(topic_sizes.max()) if len(topic_sizes) else 0,
    "topic_size_mean": round(float(topic_sizes.mean()), 2) if len(topic_sizes) else 0,
    "notes": result.notes or []
}

with open(
    os.path.join(OUT_DIR, "experiment_report.json"),
    "w",
    encoding="utf-8"
) as f:
    json.dump(report, f, indent=2)

print("\nEXPERIMENT RESULTS")
print(json.dumps(report, indent=2))
print("\nTOPIC INFORMATION")
print(topic_info.to_string(index=False))
print("\nSaved to:", os.path.abspath(OUT_DIR))
