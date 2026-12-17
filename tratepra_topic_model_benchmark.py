#!/usr/bin/env python
"""
Tratepra comparative topic-model benchmark (Dataset B: 190 RSS records).

Compares:
  1. Existing BERTopic assignments + saved topic terms (no model retraining)
  2. Latent Dirichlet Allocation (LDA)
  3. Non-negative Matrix Factorization (NMF)

All methods use the same `normalized_text` corpus rows and a fixed 16-topic
setting for LDA/NMF. The script reports C_v, sliding-window NPMI, topic
diversity, topic count, document coverage, and runtime.

Important:
- This is an exploratory topic-quality benchmark, not trend-prediction accuracy.
- BERTopic's 37 noise documents are retained as noise; coherence excludes -1.
- LDA/NMF assign every usable document, so coverage is not directly equivalent.
- The existing BERTopic model is not retrained. Its saved assignments and terms
  are evaluated against the same corpus.
- Original data files are read-only; all outputs go to a new output directory.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from gensim.corpora import Dictionary
from gensim.models.coherencemodel import CoherenceModel
from sklearn.decomposition import LatentDirichletAllocation, NMF
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer


TOKEN_RE = re.compile(r"\b\w\w+\b", flags=re.UNICODE)
N_TOPICS = 16
TOP_N_WORDS = 10
RANDOM_STATE = 42


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(str(text).lower())


def load_topic_terms(path: Path) -> dict[int, list[str]]:
    """Read common BERTopic topic_terms.json layouts without guessing IDs."""
    raw = json.loads(path.read_text(encoding="utf-8"))

    # Unwrap common container keys.
    if isinstance(raw, dict):
        for key in ("topics", "topic_terms", "representations", "topic_representations"):
            if key in raw and isinstance(raw[key], (dict, list)):
                raw = raw[key]
                break

    result: dict[int, list[str]] = {}

    def add(topic_key: Any, words: Any) -> None:
        try:
            topic_id = int(topic_key)
        except (TypeError, ValueError):
            return
        if topic_id == -1:
            return
        if isinstance(words, dict):
            # BERTopic may store [(word, weight)] or word: weight mappings.
            words = list(words.keys())
        if not isinstance(words, list):
            return
        cleaned = []
        for item in words:
            word = item[0] if isinstance(item, (list, tuple)) and item else item
            if isinstance(word, str) and word.strip():
                cleaned.append(word.strip().lower())
        if cleaned:
            result[topic_id] = cleaned[:TOP_N_WORDS]

    if isinstance(raw, dict):
        for key, value in raw.items():
            add(key, value)
    elif isinstance(raw, list):
        # Support list entries like {"topic": 0, "words": [...]}.
        for item in raw:
            if isinstance(item, dict):
                key = item.get("topic_id", item.get("topic", item.get("id")))
                words = item.get("words", item.get("terms", item.get("representation")))
                add(key, words)

    if not result:
        raise ValueError(
            f"Could not parse topic terms from {path}. Expected a mapping "
            "of topic_id -> list of words, or a list of topic objects."
        )
    return result


def coherence_scores(
    topics: list[list[str]],
    texts: list[list[str]],
    dictionary: Dictionary,
) -> tuple[float | None, float | None, int, int]:
    valid = [
        [w for w in topic if w in dictionary.token2id]
        for topic in topics
    ]
    valid = [t for t in valid if len(t) >= 2]
    if not valid:
        return None, None, 0, 0

    cv = CoherenceModel(
        topics=valid, texts=texts, dictionary=dictionary,
        coherence="c_v", window_size=110, processes=1
    ).get_coherence()

    npmi = CoherenceModel(
        topics=valid, texts=texts, dictionary=dictionary,
        coherence="c_npmi", window_size=10, processes=1
    ).get_coherence()

    return float(cv), float(npmi), len(valid), sum(len(t) for t in valid)


def topic_diversity(topics: list[list[str]]) -> float | None:
    words = [w for topic in topics for w in topic[:TOP_N_WORDS]]
    if not words:
        return None
    return len(set(words)) / len(words)


def extract_top_words(matrix: np.ndarray, feature_names: np.ndarray) -> list[list[str]]:
    topics = []
    for row in matrix:
        # Stable sorting makes ties deterministic.
        indices = np.argsort(-row, kind="stable")[:TOP_N_WORDS]
        topics.append([str(feature_names[i]).lower() for i in indices if row[i] > 0])
    return topics


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(),
                        help="Tratepra repository root (default: current directory)")
    parser.add_argument("--output", type=Path, default=None,
                        help="Output directory (default: evaluation/method_comparison/run_<timestamp>)")
    parser.add_argument("--topics", type=int, default=N_TOPICS,
                        help="LDA/NMF topic count; default 16 to match BERTopic non-noise topics")
    args = parser.parse_args()

    root = args.root.resolve()
    corpus_path = root / "backend/evaluation_data/corpus.csv"
    assignments_path = root / "backend/evaluation_data/bertopic_results/topic_assignments.csv"
    terms_path = root / "backend/evaluation_data/bertopic_results/topic_terms.json"

    for path in (corpus_path, assignments_path, terms_path):
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")

    stamp = time.strftime("%Y%m%d_%H%M%S")
    out_dir = args.output.resolve() if args.output else (
        root / "evaluation/method_comparison" / f"run_{stamp}"
    )
    out_dir.mkdir(parents=True, exist_ok=False)

    corpus = pd.read_csv(corpus_path)
    assignments = pd.read_csv(assignments_path)

    required_corpus = {"document_id", "normalized_text"}
    required_assignments = {"document_id", "topic_id"}
    if not required_corpus.issubset(corpus.columns):
        raise ValueError(f"Corpus must contain columns: {sorted(required_corpus)}")
    if not required_assignments.issubset(assignments.columns):
        raise ValueError(f"Assignments must contain columns: {sorted(required_assignments)}")

    if corpus["document_id"].duplicated().any():
        raise ValueError("Duplicate document_id values found in corpus.")
    if assignments["document_id"].duplicated().any():
        raise ValueError("Duplicate document_id values found in assignments.")

    merged = corpus[["document_id", "normalized_text"]].merge(
        assignments[["document_id", "topic_id"]],
        on="document_id", how="left", validate="one_to_one"
    )
    if merged["topic_id"].isna().any():
        raise ValueError("Some corpus records have no BERTopic assignment.")
    if len(merged) != len(corpus) or len(merged) != len(assignments):
        raise ValueError("Corpus and BERTopic assignments are not one-to-one aligned.")

    texts_raw = merged["normalized_text"].fillna("").astype(str).tolist()
    texts = [tokenize(t) for t in texts_raw]
    usable = [i for i, tokens in enumerate(texts) if len(tokens) >= 2]
    if len(usable) != len(texts):
        print(f"WARNING: {len(texts) - len(usable)} documents have fewer than 2 tokens and are excluded from LDA/NMF fitting.")
    if len(usable) < args.topics:
        raise ValueError("Not enough usable documents for the requested topic count.")

    fit_texts = [texts_raw[i] for i in usable]
    fit_tokens = [texts[i] for i in usable]
    # BERTopic: evaluate the saved model outputs; do not refit or alter them.
    saved_terms = load_topic_terms(terms_path)
    bertopic_topics = [saved_terms[k] for k in sorted(saved_terms)]

    # Match the existing Tratepra coherence protocol: add each saved BERTopic
    # phrase as a phrase-token when it occurs in a document. Ordinary unigram
    # tokens remain present for LDA/NMF coherence calculations.
    coherence_texts = []
    for raw_text, tokens in zip(texts_raw, texts):
        augmented = list(tokens)
        lower_text = raw_text.lower()
        for phrase in {w for topic in bertopic_topics for w in topic if " " in w}:
            if re.search(r"(?<!\\w)" + re.escape(phrase) + r"(?!\\w)", lower_text):
                augmented.append(phrase)
        coherence_texts.append(augmented)
    dictionary = Dictionary(coherence_texts)
    bertopic_cv, bertopic_npmi, bertopic_valid, _ = coherence_scores(
        bertopic_topics, coherence_texts, dictionary
    )
    bertopic_labels = merged["topic_id"].astype(int)
    nonnoise = bertopic_labels != -1

    results: list[dict[str, Any]] = [{
        "method": "BERTopic_existing",
        "n_topics": int(bertopic_labels[nonnoise].nunique()),
        "documents_in_fit": len(merged),
        "documents_assigned": int(nonnoise.sum()),
        "assignment_coverage_pct": round(float(nonnoise.mean() * 100), 4),
        "noise_documents": int((~nonnoise).sum()),
        "coherence_topics_valid": bertopic_valid,
        "c_v": bertopic_cv,
        "sliding_window_npmi": bertopic_npmi,
        "topic_diversity": topic_diversity(bertopic_topics),
        "fit_seconds": None,
        "notes": "Existing saved assignments/terms; noise excluded from coherence."
    }]

    # Shared vocabulary boundary. LDA uses counts; NMF uses TF-IDF from same
    # tokenization and vocabulary. No labels are used for either model.
    count_vectorizer = CountVectorizer(
        lowercase=True, token_pattern=r"(?u)\b\w\w+\b",
        min_df=2, max_df=0.95
    )
    X_counts = count_vectorizer.fit_transform(fit_texts)
    if X_counts.shape[1] < args.topics:
        raise ValueError("Vocabulary too small after min_df/max_df filtering.")
    feature_names = count_vectorizer.get_feature_names_out()

    tfidf_vectorizer = TfidfVectorizer(
        lowercase=True, token_pattern=r"(?u)\b\w\w+\b",
        min_df=2, max_df=0.95, vocabulary=count_vectorizer.vocabulary_,
        sublinear_tf=True, norm="l2"
    )
    X_tfidf = tfidf_vectorizer.fit_transform(fit_texts).tocsr()
    # Ensure SciPy sparse buffers have explicit contiguous NumPy storage.
    X_tfidf.data = np.ascontiguousarray(X_tfidf.data)
    X_tfidf.indices = np.ascontiguousarray(X_tfidf.indices)
    X_tfidf.indptr = np.ascontiguousarray(X_tfidf.indptr)

    model_specs = [
        ("LDA", LatentDirichletAllocation(
            n_components=args.topics, random_state=RANDOM_STATE,
            learning_method="batch", max_iter=50, evaluate_every=-1,
            n_jobs=1
        ), X_counts),
        ("NMF", NMF(
            n_components=args.topics, init="nndsvda",
            random_state=RANDOM_STATE, max_iter=1000,
            solver="mu", beta_loss="frobenius"
        ), X_tfidf),
    ]

    per_topic_rows = []
    for name, model, X in model_specs:
        started = time.perf_counter()
        model.fit(X)
        elapsed = time.perf_counter() - started
        topics = extract_top_words(model.components_, feature_names)
        cv, npmi, valid_count, _ = coherence_scores(topics, coherence_texts, dictionary)

        results.append({
            "method": name,
            "n_topics": len(topics),
            "documents_in_fit": len(fit_texts),
            "documents_assigned": len(fit_texts),
            "assignment_coverage_pct": 100.0,
            "noise_documents": 0,
            "coherence_topics_valid": valid_count,
            "c_v": cv,
            "sliding_window_npmi": npmi,
            "topic_diversity": topic_diversity(topics),
            "fit_seconds": round(elapsed, 4),
            "notes": f"Unsupervised fit on same usable documents; fixed k={args.topics}; seed={RANDOM_STATE}."
        })
        for topic_idx, words in enumerate(topics):
            per_topic_rows.append({
                "method": name, "topic_id": topic_idx,
                "top_words": " | ".join(words)
            })

    for topic_idx, words in enumerate(bertopic_topics):
        per_topic_rows.append({
            "method": "BERTopic_existing",
            "topic_id": sorted(saved_terms)[topic_idx],
            "top_words": " | ".join(words)
        })

    results_df = pd.DataFrame(results)
    results_df.to_csv(out_dir / "comparison_summary.csv", index=False)
    pd.DataFrame(per_topic_rows).to_csv(out_dir / "topic_terms_comparison.csv", index=False)

    metadata = {
        "corpus": str(corpus_path.relative_to(root)),
        "assignments": str(assignments_path.relative_to(root)),
        "topic_terms": str(terms_path.relative_to(root)),
        "corpus_rows": int(len(corpus)),
        "usable_documents_for_lda_nmf": int(len(fit_texts)),
        "bertopic_assigned_documents": int(nonnoise.sum()),
        "bertopic_noise_documents": int((~nonnoise).sum()),
        "topic_count_for_lda_nmf": int(args.topics),
        "random_state": RANDOM_STATE,
        "text_column": "normalized_text",
        "tokenization": "lowercase Unicode word tokens, regex \\b\\w\\w+\\b",
        "vectorization": {
            "LDA": "CountVectorizer, min_df=2, max_df=0.95",
            "NMF": "TF-IDF, same vocabulary, min_df=2, max_df=0.95, sublinear_tf=True"
        },
        "coherence": {
            "C_v": "Gensim c_v, window_size=110, processes=1",
            "NPMI": "Gensim c_npmi, sliding window_size=10, processes=1",
            "dictionary": "Gensim Dictionary over tokenized normalized_text; saved BERTopic multiword terms are added as phrase tokens when present, matching the existing Tratepra coherence protocol",
            "aggregation": "Unweighted mean over valid topics"
        },
        "topic_diversity": "Unique top-10 words divided by total top-10 word slots",
        "comparability_caveat": "BERTopic existing model has a noise partition; LDA/NMF assign all usable documents. Coherence uses the same corpus tokenization and estimator, but topic models differ in representation and assignment behaviour.",
        "interpretation_caveat": "No human gold labels or temporal holdout are used. Do not interpret results as accuracy, F1, trend-prediction performance, or proof of Tratepra superiority."
    }
    (out_dir / "run_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )

    report = [
        "# Tratepra topic-model comparison",
        "",
        f"- Corpus records: {len(corpus)}",
        f"- Usable records for LDA/NMF: {len(fit_texts)}",
        f"- LDA/NMF topic count: {args.topics}",
        "- Models: existing BERTopic, LDA, NMF",
        "- Metrics: C_v, sliding-window NPMI, topic diversity, assignment coverage, runtime",
        "",
        "## Results",
        "",
        "```text",
        results_df.to_string(index=False),
        "```",
        "",
        "## Interpretation limits",
        "",
        "- This is an exploratory unsupervised topic-quality comparison.",
        "- It does not measure trend-detection accuracy, precision, recall, F1, or early-detection lead time.",
        "- BERTopic noise documents are not assigned to a topic; LDA and NMF assign every usable document.",
        "- The corpus was collected in one batch; publication-week counts are not a longitudinal trend benchmark.",
        "- A fair predictive comparison requires a longitudinal time split and independent human topic/relevance labels.",
        ""
    ]
    (out_dir / "COMPARISON_REPORT.md").write_text("\n".join(report), encoding="utf-8")

    print("\n=== Comparison complete ===")
    print(results_df.to_string(index=False))
    print(f"\nOutputs: {out_dir}")
    print("Original corpus, assignments, and topic terms were not modified.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise

