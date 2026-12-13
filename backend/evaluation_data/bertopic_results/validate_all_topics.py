"""Independent rule-based diagnostic for the Tratepra BERTopic workbook.

The current environment has no cached text-classification or language model.
This script therefore uses a deterministic, weighted phrase taxonomy over only
the title and available description. It does not import or consult the existing
AI suggestions, download models, access the network, or make human decisions.

Run from the repository root with:
    backend\\.venv\\Scripts\\python.exe backend\\evaluation_data\\bertopic_results\\validate_all_topics.py

Outputs are written beside this script. Automated comparisons are diagnostic
signals only; they are not human ground truth or research performance metrics.
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font
from openpyxl.utils.exceptions import InvalidFileException


SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_PATH = SCRIPT_DIR / "Tratepra_AI_Assisted_Annotations.xlsx"
TOPIC_TERMS_PATH = SCRIPT_DIR / "topic_terms.json"
OUTPUT_CSV = SCRIPT_DIR / "independent_validation_results.csv"
OUTPUT_XLSX = SCRIPT_DIR / "independent_validation_results.xlsx"
OUTPUT_JSON = SCRIPT_DIR / "independent_validation_report.json"
ANNOTATE_SHEET = "Annotate"
RESULTS_SHEET = "IndependentValidation"
REPORT_SHEET = "ValidationReport"
EXPECTED_DOCUMENT_COUNT = 190

REQUIRED_COLUMNS = ("document_id", "title", "description", "topic_id")
RESULT_COLUMNS = (
    "independent_validation_method",
    "independent_subject",
    "independent_classification_status",
    "independent_classification_confidence",
    "independent_candidate_subjects",
    "independent_evidence",
    "bertopic_keywords_used",
    "bertopic_keywords_source",
    "independent_keyword_overlap",
    "independent_validation_status",
    "validation_explanation",
    "cluster_diagnostic",
    "cluster_independent_subject_distribution",
    "cluster_is_mixed",
    "possible_duplicate_ids",
    "possible_duplicate_evidence",
)

METHOD_NAME = "Independent deterministic weighted phrase-rule diagnostic"
METHOD_DESCRIPTION = (
    "A separately authored phrase taxonomy scores exact normalized phrase matches "
    "in title (2 points) and description (1 point). The existing AI suggestion fields, "
    "BERTopic keywords, and topic IDs are excluded from subject classification. "
    "BERTopic topic IDs and keywords are used only in the subsequent comparison. "
    "This is a transparent heuristic, not an LLM or a human evaluator."
)
NO_PERFORMANCE_METRIC_NOTE = (
    "Agreement and disagreement are descriptive comparisons between two automated "
    "outputs, not human ground truth and not a research performance measure."
)

# Phrase lists are intentionally scoped to document subjects and are not loaded
# from the previous suggestion or review scripts.
SUBJECT_RULES: dict[str, tuple[str, ...]] = {
    "Cybersecurity": (
        "cybersecurity", "cyber attack", "cyberattack", "cyberattacks", "cyber threat",
        "cyber defense", "cyber defence", "phishing", "ransomware",
        "malware", "scam detection", "ai scam", "fraud detection",
    ),
    "Healthcare and medicine": (
        "healthcare", "health care", "medical", "medicine", "hospital",
        "clinical", "patient", "parkinson", "cancer", "diagnostic",
        "medical research",
    ),
    "Education and learning": (
        "education", "schoolwork", "school", "classroom", "student",
        "teacher", "college students", "university students", "college degree",
        "university degree", "math majors", "exam", "learning",
    ),
    "Finance and markets": (
        "stock", "stocks", "investment", "investments", "financial",
        "finance", "share price", "asset management", "initial public offering",
        "labor market", "labour market", "economic outlook",
    ),
    "Public policy and governance": (
        "regulation", "regulatory", "legislation", "governance", "public policy",
        "government", "department of energy", "public sector", "congress",
        "presidential election", "apec", "human rights",
    ),
    "Developer tools and AI agents": (
        "coding agent", "coding agents", "ai agent", "ai agents", "agentic",
        "vibe coding", "ai coding", "coding assistant", "coding harness",
        "developer tools", "developer tool", "code cli", "software development",
    ),
    "Cloud and computing infrastructure": (
        "cloud infrastructure", "cloud computing", "google cloud", "amazon bedrock",
        "amazon sagemaker", "data center", "data centre", "gpu", "tpu",
        "inference infrastructure", "computing infrastructure",
    ),
    "AI model releases and capabilities": (
        "open-source model", "open source model", "open-weight model",
        "open weight model", "model release", "model releases", "model weights",
        "releases weights", "language model", "multimodal model",
        "launches a model", "launches new model", "new ai model", "model",
        "models", "open sources the",
    ),
    "Science and research": (
        "scientific", "research", "researcher", "researchers", "study finds",
        "scientific discovery", "scientific discoveries", "breakthrough",
        "breakthroughs", "discovery series", "science", "data science",
        "data analysis",
    ),
    "Business and workplace adoption": (
        "business adoption", "businesses adopting", "enterprise ai",
        "traditional industries", "workforce", "workplace", "business advantage",
        "business productivity", "customer experience", "business should know",
        "business", "industry",
    ),
    "Society, ethics, and human impacts": (
        "ethics", "ethical", "societal", "social impact", "social effects",
        "human thinking", "humanizing", "consciousness", "children",
        "disinformation", "misinformation", "deepfake",
    ),
    "Technology careers and guides": (
        "software engineer skills", "computer science degree", "tech careers",
        "technology careers", "programming certification", "programming certifications",
        "programming language", "in-demand fields", "technology trends", "tech jobs",
        "highest paying tech jobs", "data management trends", "analytics trends",
        "best programming languages", "best apps", "ai skills", "ai careers",
    ),
    "Cryptocurrency and digital assets": (
        "cryptocurrency", "crypto price", "crypto market", "bitcoin", "ethereum",
        "tokenomics",
    ),
    "Web domains and hosting": (
        "domain extension", "domain extensions", "domain name", "domain names",
        "web hosting", "hosting for developers",
    ),
    "Real-estate and local development": (
        "real estate redevelopment", "shoppingtown", "local redevelopment",
        "redevelopment project",
    ),
    "Technology awards": (
        "ict awards", "technology awards", "technology award",
    ),
    "Film and entertainment": (
        "steelbook", "film re-release", "film rerelease", "movie re-release",
        "movie rerelease",
    ),
}

GENERAL_AI_TERMS = (
    "artificial intelligence", "generative ai", "machine learning",
    "large language model", "large language models", "a i", "ai",
)

STOP_WORDS = {
    "about", "after", "amid", "and", "are", "but", "for", "from", "how",
    "into", "its", "new", "not", "our", "over", "the", "their", "this",
    "through", "with", "will", "what", "when", "where", "which", "who",
    "why", "use", "using", "says", "said", "latest",
    "ai", "artificial", "intelligence", "technology", "news", "daily",
    "magazine", "best", "top", "trend", "trends", "ranked", "year",
}
SHORT_TECH_TERMS = {"api", "aws", "gpu", "llm", "tpu"}


@dataclass(frozen=True)
class TextClassification:
    subject: str
    status: str
    confidence: str
    candidates: tuple[str, ...]
    matched_terms: tuple[str, ...]
    evidence: str


def _cell_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and pd.isna(value):
        return ""
    return str(value).strip()


def _normalize(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold()
    return re.sub(r"[^\w]+", " ", value, flags=re.UNICODE).strip()


def _contains_phrase(text: str, phrase: str) -> bool:
    normalized_text = f" {_normalize(text)} "
    normalized_phrase = f" {_normalize(phrase)} "
    return normalized_phrase in normalized_text


def _source_evidence(title: str, description: str, matched_terms: list[str]) -> str:
    parts: list[str] = []
    if title:
        parts.append(f"title={title[:280]!r}")
    if description:
        parts.append(f"description={description[:280]!r}")
    if matched_terms:
        parts.append(f"matched rule phrases={'; '.join(matched_terms[:8])}")
    if not parts:
        return "Observed input: title and description are both empty."
    return "Observed workbook text: " + " | ".join(parts)


def classify_document(title: Any, description: Any) -> TextClassification:
    """Classify only supplied title/description with the independent rule set."""
    title_text = _cell_text(title)
    description_text = _cell_text(description)
    combined = f"{title_text} {description_text}".strip()
    if len(_normalize(combined)) < 8:
        return TextClassification(
            subject="Ambiguous",
            status="ambiguous",
            confidence="insufficient",
            candidates=(),
            matched_terms=(),
            evidence=_source_evidence(title_text, description_text, []),
        )

    scores: Counter[str] = Counter()
    matched_by_subject: dict[str, list[str]] = defaultdict(list)
    for subject, phrases in SUBJECT_RULES.items():
        for phrase in phrases:
            title_match = bool(title_text and _contains_phrase(title_text, phrase))
            description_match = bool(
                description_text and _contains_phrase(description_text, phrase)
            )
            if title_match or description_match:
                scores[subject] += (2 if title_match else 0) + (
                    1 if description_match else 0
                )
                matched_by_subject[subject].append(phrase)

    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    if not ranked:
        matched_general_terms = [
            term for term in GENERAL_AI_TERMS if _contains_phrase(combined, term)
        ]
        if matched_general_terms:
            return TextClassification(
                subject="General AI",
                status="broad",
                confidence="low",
                candidates=("General AI",),
                matched_terms=tuple(matched_general_terms),
                evidence=_source_evidence(
                    title_text, description_text, matched_general_terms
                ),
            )
        return TextClassification(
            subject="Ambiguous",
            status="ambiguous",
            confidence="insufficient",
            candidates=(),
            matched_terms=(),
            evidence=(
                _source_evidence(title_text, description_text, [])
                + " No configured subject phrase matched the available text."
            ),
        )

    top_subject, top_score = ranked[0]
    second_score = ranked[1][1] if len(ranked) > 1 else 0
    margin = top_score - second_score
    matched_terms = tuple(matched_by_subject[top_subject])
    candidates = tuple(
        subject for subject, score in ranked if score == top_score
    )
    if top_score < 2 or margin == 0:
        ambiguous_subjects = tuple(
            subject for subject, score in ranked if score >= top_score - 1
        )
        evidence_terms = [
            phrase
            for subject in ambiguous_subjects
            for phrase in matched_by_subject[subject]
        ]
        return TextClassification(
            subject="Ambiguous",
            status="ambiguous",
            confidence="low",
            candidates=ambiguous_subjects,
            matched_terms=tuple(evidence_terms),
            evidence=_source_evidence(title_text, description_text, evidence_terms),
        )

    confidence = "high" if top_score >= 4 and margin >= 2 else "medium"
    return TextClassification(
        subject=top_subject,
        status="classified",
        confidence=confidence,
        candidates=candidates,
        matched_terms=matched_terms,
        evidence=_source_evidence(title_text, description_text, list(matched_terms)),
    )


def _topic_number(value: Any) -> int | None:
    try:
        text = _cell_text(value)
        return int(float(text)) if text else None
    except (TypeError, ValueError):
        return None


def _split_keywords(value: Any) -> list[str]:
    text = _cell_text(value)
    if not text:
        return []
    if text.upper() == "NOISE":
        return ["NOISE"]
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        parsed = None
    if isinstance(parsed, list):
        return [str(item).strip() for item in parsed if str(item).strip()]
    return [part.strip() for part in re.split(r"[,;|]", text) if part.strip()]


def _load_topic_terms(path: Path) -> dict[str, list[str]]:
    if not path.is_file():
        return {}
    with path.open("r", encoding="utf-8") as terms_file:
        content = json.load(terms_file)
    if not isinstance(content, dict):
        raise ValueError(f"Expected a JSON object in {path}.")
    return {
        str(topic_id): [str(term).strip() for term in terms if str(term).strip()]
        for topic_id, terms in content.items()
        if isinstance(terms, list)
    }


def _keywords_for(
    row: pd.Series,
    topic_terms: dict[str, list[str]],
) -> tuple[list[str], str]:
    for column in ("topic_keywords", "model_keywords"):
        terms = _split_keywords(row.get(column))
        if terms:
            return terms, column
    topic_id = _topic_number(row.get("topic_id"))
    if topic_id is not None and str(topic_id) in topic_terms:
        return topic_terms[str(topic_id)], str(TOPIC_TERMS_PATH.name)
    return [], "unavailable"


def _keyword_overlap(title: str, description: str, keywords: list[str]) -> list[str]:
    document_tokens = set(_normalize(f"{title} {description}").split())
    overlap: list[str] = []
    for keyword in keywords:
        keyword_tokens = {
            token
            for token in _normalize(keyword).split()
            if token not in STOP_WORDS
            and not token.isdigit()
            and (len(token) > 3 or token in SHORT_TECH_TERMS)
        }
        if keyword_tokens and keyword_tokens.intersection(document_tokens):
            overlap.append(keyword)
    return overlap[:8]


def _cluster_flag(size: int, category_counts: Counter[str]) -> tuple[str, str, float | None]:
    classified = sum(category_counts.values())
    if classified < 3:
        return (
            "insufficient_evidence",
            f"Only {classified} of {size} documents received a clear rule-based label.",
            None,
        )
    ordered = category_counts.most_common()
    dominant_share = ordered[0][1] / classified
    distribution = ", ".join(f"{name}={count}" for name, count in ordered)
    if len(category_counts) >= 3 or dominant_share < 0.60:
        return (
            "mixed",
            f"Potentially mixed: {len(category_counts)} independent subject labels "
            f"among {classified} classifiable documents ({distribution}).",
            dominant_share,
        )
    if len(category_counts) > 1 and dominant_share < 0.75:
        return (
            "possibly_mixed",
            f"Some subject mixing is visible ({distribution}; dominant share "
            f"{dominant_share:.0%}).",
            dominant_share,
        )
    return (
        "focused_signal",
        f"Independent labels are concentrated in {ordered[0][0]} "
        f"({ordered[0][1]}/{classified}); this is a rule-based signal, not proof "
        "of topic coherence.",
        dominant_share,
    )


def _title_core(title: str) -> str:
    core = re.sub(r"\s+[-–—]\s+[^-–—]+$", "", title)
    return _normalize(core)


def find_duplicate_pairs(
    frame: pd.DataFrame,
) -> list[dict[str, Any]]:
    pairs: list[dict[str, Any]] = []
    documents = [
        (
            _cell_text(row.get("document_id")),
            _cell_text(row.get("title")),
            _title_core(_cell_text(row.get("title"))),
        )
        for _, row in frame.iterrows()
    ]
    for index, (left_id, left_title, left_core) in enumerate(documents):
        if not left_core:
            continue
        left_tokens = set(left_core.split())
        for right_id, right_title, right_core in documents[index + 1 :]:
            if not right_core or left_id == right_id:
                continue
            right_tokens = set(right_core.split())
            union = left_tokens | right_tokens
            jaccard = len(left_tokens & right_tokens) / len(union) if union else 0.0
            sequence = SequenceMatcher(None, left_core, right_core).ratio()
            exact = left_core == right_core
            if not exact and not (
                (jaccard >= 0.82 and len(left_tokens & right_tokens) >= 4)
                or (sequence >= 0.90 and min(len(left_core), len(right_core)) >= 35)
            ):
                continue
            pairs.append(
                {
                    "document_id_1": left_id,
                    "document_id_2": right_id,
                    "title_1": left_title,
                    "title_2": right_title,
                    "evidence": (
                        "Normalized title cores match after removing a probable "
                        "publisher suffix."
                        if exact
                        else (
                            f"Title similarity only: token Jaccard {jaccard:.2f}, "
                            f"sequence similarity {sequence:.2f}."
                        )
                    ),
                    "similarity": round(max(jaccard, sequence), 4),
                }
            )
    return pairs


def _validate_frame(frame: pd.DataFrame) -> None:
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"The {ANNOTATE_SHEET} worksheet is missing columns: {missing}")
    if frame.empty:
        raise ValueError(f"The {ANNOTATE_SHEET} worksheet contains no documents.")
    if frame["document_id"].isna().any() or frame["document_id"].astype(str).duplicated().any():
        raise ValueError("Every document must have a unique, non-empty document_id.")
    collisions = [column for column in RESULT_COLUMNS if column in frame.columns]
    if collisions:
        raise ValueError(f"Input already contains validation output columns: {collisions}")


def build_results(
    frame: pd.DataFrame,
    topic_terms: dict[str, list[str]] | None = None,
    progress: bool = False,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Build validation columns and a report without mutating the input frame."""
    _validate_frame(frame)
    topic_terms = topic_terms or {}

    per_document: dict[str, dict[str, Any]] = {}
    for position, (_, row) in enumerate(frame.iterrows(), start=1):
        document_id = _cell_text(row.get("document_id"))
        title = _cell_text(row.get("title"))
        description = _cell_text(row.get("description"))
        classification = classify_document(title, description)
        keywords, keyword_source = _keywords_for(row, topic_terms)
        per_document[document_id] = {
            "classification": classification,
            "keywords": keywords,
            "keyword_source": keyword_source,
            "keyword_overlap": _keyword_overlap(title, description, keywords),
        }
        if progress and (position % 25 == 0 or position == len(frame)):
            print(f"  Classified {position}/{len(frame)} documents")

    cluster_rows: dict[int, list[str]] = defaultdict(list)
    cluster_labels: dict[int, Counter[str]] = defaultdict(Counter)
    for _, row in frame.iterrows():
        topic_id = _topic_number(row.get("topic_id"))
        if topic_id is None or topic_id == -1:
            continue
        document_id = _cell_text(row.get("document_id"))
        cluster_rows[topic_id].append(document_id)
        classification = per_document[document_id]["classification"]
        if classification.status == "classified":
            cluster_labels[topic_id][classification.subject] += 1

    cluster_diagnostics: dict[str, dict[str, Any]] = {}
    cluster_flags: dict[int, tuple[str, str, float | None]] = {}
    for topic_id, document_ids in sorted(cluster_rows.items()):
        counts = cluster_labels[topic_id]
        flag, explanation, share = _cluster_flag(len(document_ids), counts)
        cluster_flags[topic_id] = (flag, explanation, share)
        cluster_diagnostics[str(topic_id)] = {
            "topic_id": topic_id,
            "cluster_size": len(document_ids),
            "classifiable_document_count": sum(counts.values()),
            "independent_subject_counts": dict(sorted(counts.items())),
            "dominant_subject_share": share,
            "diagnostic": flag,
            "explanation": explanation,
        }

    duplicate_pairs = find_duplicate_pairs(frame)
    duplicates_by_id: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for pair in duplicate_pairs:
        duplicates_by_id[pair["document_id_1"]].append(
            {
                "document_id": pair["document_id_2"],
                "title": pair["title_2"],
                "evidence": pair["evidence"],
                "similarity": pair["similarity"],
            }
        )
        duplicates_by_id[pair["document_id_2"]].append(
            {
                "document_id": pair["document_id_1"],
                "title": pair["title_1"],
                "evidence": pair["evidence"],
                "similarity": pair["similarity"],
            }
        )

    computed_rows: list[dict[str, Any]] = []
    uncertain_cases: list[dict[str, Any]] = []
    for _, row in frame.iterrows():
        document_id = _cell_text(row.get("document_id"))
        title = _cell_text(row.get("title"))
        description = _cell_text(row.get("description"))
        topic_id = _topic_number(row.get("topic_id"))
        data = per_document[document_id]
        classification: TextClassification = data["classification"]
        keywords: list[str] = data["keywords"]
        keyword_overlap: list[str] = data["keyword_overlap"]
        duplicate_matches = duplicates_by_id.get(document_id, [])
        cluster_counts = (
            cluster_labels.get(topic_id, Counter()).copy()
            if topic_id is not None and topic_id != -1
            else Counter()
        )
        if classification.status == "classified" and cluster_counts[classification.subject]:
            cluster_counts[classification.subject] -= 1
            if cluster_counts[classification.subject] == 0:
                del cluster_counts[classification.subject]

        cluster_distribution = ", ".join(
            f"{subject}={count}" for subject, count in cluster_counts.most_common()
        )
        cluster_flag, cluster_explanation, _ = (
            cluster_flags.get(topic_id, ("not_assessed", "No non-noise cluster profile.", None))
            if topic_id is not None and topic_id != -1
            else ("not_assessed", "Noise or invalid topic ID; no cluster profile.", None)
        )

        if topic_id == -1:
            validation_status = "noise"
            explanation = (
                "topic_id is -1, so BERTopic assigned this document to noise and there "
                "is no cluster assignment to agree or disagree with. The independent "
                f"title/description rule label is {classification.subject!r}."
            )
        elif topic_id is None:
            validation_status = "ambiguous"
            explanation = "The topic_id is missing or invalid; an assignment comparison cannot be made."
        elif classification.status != "classified":
            validation_status = "ambiguous"
            explanation = (
                "The title/description did not produce one sufficiently distinct "
                "independent rule label, so no assignment-fit conclusion is made."
            )
        elif cluster_flag != "focused_signal":
            validation_status = "ambiguous"
            explanation = (
                f"The independent subject label is {classification.subject!r}, but the "
                f"cluster is {cluster_flag}: {cluster_explanation}"
            )
        elif sum(cluster_counts.values()) < 2:
            validation_status = "ambiguous"
            explanation = (
                f"The independent subject label is {classification.subject!r}, but fewer "
                "than two other documents have clear independent labels for comparison."
            )
        else:
            dominant_subject, dominant_count = cluster_counts.most_common(1)[0]
            peer_count = sum(cluster_counts.values())
            dominant_share = dominant_count / peer_count
            if dominant_share < 0.75:
                validation_status = "ambiguous"
                explanation = (
                    f"Other classifiable documents in topic {topic_id} do not show a "
                    f"strong subject majority ({cluster_distribution}); comparison remains ambiguous."
                )
            elif classification.subject == dominant_subject:
                validation_status = "likely_match"
                explanation = (
                    f"The independent text label {classification.subject!r} matches the "
                    f"dominant label among other classifiable documents in topic {topic_id} "
                    f"({dominant_count}/{peer_count}). This is an automated agreement signal only."
                )
            else:
                validation_status = "likely_mismatch"
                explanation = (
                    f"The independent text label {classification.subject!r} differs from "
                    f"the dominant label among other classifiable documents in topic {topic_id} "
                    f"({dominant_subject!r}, {dominant_count}/{peer_count}). This is an automated "
                    "disagreement signal for human review, not a ground-truth decision."
                )

        if keyword_overlap:
            explanation += (
                " Title/description terms also overlap with BERTopic keywords: "
                f"{', '.join(keyword_overlap)}; keyword overlap is contextual evidence, "
                "not the independent classification answer."
            )
        else:
            explanation += (
                " No informative title/description token overlap was found with the "
                "available BERTopic keywords; keyword absence alone does not establish a mismatch."
            )

        duplicate_ids = "; ".join(match["document_id"] for match in duplicate_matches)
        duplicate_evidence = " | ".join(
            f"{match['document_id']}: {match['title']} ({match['evidence']})"
            for match in duplicate_matches
        )
        computed = {
            "independent_validation_method": METHOD_NAME,
            "independent_subject": classification.subject,
            "independent_classification_status": classification.status,
            "independent_classification_confidence": classification.confidence,
            "independent_candidate_subjects": "; ".join(classification.candidates),
            "independent_evidence": classification.evidence,
            "bertopic_keywords_used": "; ".join(keywords),
            "bertopic_keywords_source": data["keyword_source"],
            "independent_keyword_overlap": "; ".join(keyword_overlap),
            "independent_validation_status": validation_status,
            "validation_explanation": explanation,
            "cluster_diagnostic": cluster_explanation,
            "cluster_independent_subject_distribution": cluster_distribution,
            "cluster_is_mixed": cluster_flag,
            "possible_duplicate_ids": duplicate_ids,
            "possible_duplicate_evidence": duplicate_evidence,
        }
        computed_rows.append(computed)
        if validation_status == "ambiguous" or classification.status != "classified":
            uncertain_cases.append(
                {
                    "document_id": document_id,
                    "title": title,
                    "topic_id": topic_id,
                    "independent_subject": classification.subject,
                    "classification_status": classification.status,
                    "validation_status": validation_status,
                    "evidence": classification.evidence,
                    "explanation": explanation,
                }
            )

    results = frame.copy(deep=True)
    for column in RESULT_COLUMNS:
        results[column] = [row[column] for row in computed_rows]
    status_counts = Counter(results["independent_validation_status"])
    classification_counts = Counter(results["independent_classification_status"])
    classifiable_count = int((results["independent_classification_status"] == "classified").sum())
    match_count = status_counts["likely_match"]
    mismatch_count = status_counts["likely_mismatch"]
    decision_count = match_count + mismatch_count
    topic_sizes = Counter(
        str(_topic_number(value))
        for value in frame["topic_id"]
        if _topic_number(value) is not None
    )
    noise_count = topic_sizes.get("-1", 0)

    report: dict[str, Any] = {
        "report_version": 1,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "method": {
            "name": METHOD_NAME,
            "description": METHOD_DESCRIPTION,
            "model_used": None,
            "external_api_calls": False,
            "model_downloads": False,
            "classification_inputs": ["title", "description"],
            "ignored_for_classification": [
                "ai_suggested_topic_label",
                "ai_suggested_relevance",
                "topic_id",
                "topic_keywords",
                "model_keywords",
            ],
            "title_weight": 2,
            "description_weight": 1,
            "ambiguous_when": (
                "No phrase rule matched, text was insufficient, the leading score was "
                "below 2, or the top two subject scores tied."
            ),
            "subject_rules": {label: list(phrases) for label, phrases in SUBJECT_RULES.items()},
            "general_ai_fallback_terms": list(GENERAL_AI_TERMS),
        },
        "dataset": {
            "input_workbook": INPUT_PATH.name,
            "worksheet": ANNOTATE_SHEET,
            "document_count": len(frame),
            "expected_document_count": EXPECTED_DOCUMENT_COUNT,
            "all_expected_documents_processed": len(frame) == EXPECTED_DOCUMENT_COUNT,
            "source_fields_preserved": list(frame.columns),
            "ai_suggestion_fields_used_as_answers": False,
            "random_sampling_used": False,
            "random_seed": None,
        },
        "coverage": {
            "independent_text_classified_count": classifiable_count,
            "independent_text_classification_coverage": (
                classifiable_count / len(frame) if len(frame) else None
            ),
            "broad_general_ai_fallback_count": classification_counts["broad"],
            "unresolved_text_classification_count": classification_counts["ambiguous"],
            "classification_status_counts": dict(classification_counts),
            "assignment_comparison_count": decision_count,
            "assignment_comparison_coverage": (
                decision_count / max(1, len(frame) - noise_count)
            ),
            "uncertain_case_count": len(uncertain_cases),
        },
        "automated_comparison": {
            "likely_match_count": match_count,
            "likely_mismatch_count": mismatch_count,
            "ambiguous_count": status_counts["ambiguous"],
            "noise_document_count": status_counts["noise"],
            "decidable_non_noise_comparison_count": decision_count,
            "automated_disagreement_rate": (
                mismatch_count / decision_count if decision_count else None
            ),
            "disagreement_rate_denominator": (
                "likely_match_count + likely_mismatch_count; excludes noise and ambiguous cases"
            ),
            "interpretation_note": NO_PERFORMANCE_METRIC_NOTE,
        },
        "noise": {
            "document_count": noise_count,
            "rate": noise_count / len(frame) if len(frame) else None,
        },
        "cluster_sizes": dict(sorted(topic_sizes.items(), key=lambda item: int(item[0]))),
        "cluster_diagnostics": cluster_diagnostics,
        "mixed_or_potentially_mixed_clusters": [
            diagnostic
            for diagnostic in cluster_diagnostics.values()
            if diagnostic["diagnostic"] in {"mixed", "possibly_mixed"}
        ],
        "possible_duplicate_pairs": duplicate_pairs,
        "uncertain_cases": uncertain_cases,
        "research_safeguards": [
            "Automated agreement is not human ground truth.",
            "The script reports descriptive agreement/disagreement only.",
            "No precision, recall, F1, or accuracy metrics are computed.",
            "Evidence excerpts come only from the workbook title and description.",
            "BERTopic keywords are contextual evidence and do not determine the subject label.",
            "Existing human annotation and AI suggestion columns are preserved, not modified.",
        ],
    }
    return results, report


def _excel_value(value: Any) -> Any:
    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()
    if isinstance(value, (list, tuple, dict)):
        return json.dumps(value, ensure_ascii=False)
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    if hasattr(value, "item"):
        return value.item()
    return value


def _make_temp_path(destination: Path) -> Path:
    file_descriptor, name = tempfile.mkstemp(
        prefix=f".{destination.stem}-",
        suffix=destination.suffix,
        dir=destination.parent,
    )
    os.close(file_descriptor)
    return Path(name)


def write_outputs(
    results: pd.DataFrame,
    report: dict[str, Any],
    input_path: Path,
    output_directory: Path,
) -> tuple[Path, Path, Path]:
    output_directory.mkdir(parents=True, exist_ok=True)
    csv_path = output_directory / OUTPUT_CSV.name
    xlsx_path = output_directory / OUTPUT_XLSX.name
    json_path = output_directory / OUTPUT_JSON.name
    report["outputs"] = {
        "csv": csv_path.name,
        "xlsx": xlsx_path.name,
        "json": json_path.name,
    }
    temporary_paths = {
        csv_path: _make_temp_path(csv_path),
        xlsx_path: _make_temp_path(xlsx_path),
        json_path: _make_temp_path(json_path),
    }
    workbook = None
    try:
        results.to_csv(temporary_paths[csv_path], index=False, encoding="utf-8")
        with temporary_paths[json_path].open("w", encoding="utf-8", newline="\n") as report_file:
            json.dump(report, report_file, ensure_ascii=False, indent=2)
            report_file.write("\n")

        workbook = load_workbook(input_path)
        if RESULTS_SHEET in workbook.sheetnames or REPORT_SHEET in workbook.sheetnames:
            raise ValueError(
                "The input workbook already contains an independent validation sheet; "
                "use the original assisted workbook as input."
            )
        result_sheet = workbook.create_sheet(RESULTS_SHEET)
        result_sheet.freeze_panes = "A2"
        result_sheet.append(list(results.columns))
        for cell in result_sheet[1]:
            cell.font = Font(bold=True)
        for row in results.itertuples(index=False, name=None):
            result_sheet.append([_excel_value(value) for value in row])
        result_sheet.auto_filter.ref = (
            f"A1:{result_sheet.cell(1, len(results.columns)).column_letter}"
            f"{result_sheet.max_row}"
        )

        report_sheet = workbook.create_sheet(REPORT_SHEET)
        report_sheet.append(["Section", "Metric", "Value"])
        for cell in report_sheet[1]:
            cell.font = Font(bold=True)
        report_sheet.append(["coverage", "document_count", report["dataset"]["document_count"]])
        report_sheet.append([
            "coverage",
            "independent_text_classified_count",
            report["coverage"]["independent_text_classified_count"],
        ])
        report_sheet.append([
            "comparison",
            "automated_disagreement_rate",
            report["automated_comparison"]["automated_disagreement_rate"],
        ])
        report_sheet.append(["noise", "document_count", report["noise"]["document_count"]])
        report_sheet.append(["noise", "rate", report["noise"]["rate"]])
        report_sheet.append([
            "safeguard",
            "interpretation",
            report["automated_comparison"]["interpretation_note"],
        ])
        for topic_id, diagnostic in report["cluster_diagnostics"].items():
            report_sheet.append([
                "cluster",
                f"topic_id={topic_id}",
                json.dumps(diagnostic, ensure_ascii=False),
            ])
        workbook.save(temporary_paths[xlsx_path])
        workbook.close()
        workbook = None

        check_frame = pd.read_excel(
            temporary_paths[xlsx_path],
            sheet_name=RESULTS_SHEET,
            engine="openpyxl",
        )
        if len(check_frame) != len(results):
            raise ValueError("Workbook output validation failed: row count changed.")
        if list(check_frame.columns) != list(results.columns):
            raise ValueError("Workbook output validation failed: columns changed.")
        if not check_frame["document_id"].astype(str).equals(results["document_id"].astype(str)):
            raise ValueError("Workbook output validation failed: document IDs changed.")

        for destination, temporary_path in temporary_paths.items():
            os.replace(temporary_path, destination)
    except Exception:
        if workbook is not None:
            workbook.close()
        for temporary_path in temporary_paths.values():
            if temporary_path.exists():
                temporary_path.unlink()
        raise
    return csv_path, xlsx_path, json_path


def run_pipeline(
    input_path: Path = INPUT_PATH,
    output_directory: Path = SCRIPT_DIR,
    expected_count: int = EXPECTED_DOCUMENT_COUNT,
) -> dict[str, Any]:
    if not input_path.is_file():
        raise FileNotFoundError(f"Input workbook was not found: {input_path}")
    print(f"Reading {input_path}")
    frame = pd.read_excel(
        input_path,
        sheet_name=ANNOTATE_SHEET,
        engine="openpyxl",
    )
    _validate_frame(frame)
    if len(frame) != expected_count:
        raise ValueError(
            f"Expected {expected_count} documents but found {len(frame)}; "
            "refusing to report incomplete coverage."
        )
    topic_terms = _load_topic_terms(input_path.parent / TOPIC_TERMS_PATH.name)
    print(
        f"Using {METHOD_NAME}; no model downloads or external API calls. "
        f"Processing all {len(frame)} documents..."
    )
    results, report = build_results(frame, topic_terms, progress=True)
    report["dataset"]["input_workbook"] = input_path.name
    report["dataset"]["expected_document_count"] = expected_count
    report["dataset"]["all_expected_documents_processed"] = len(frame) == expected_count
    written = write_outputs(results, report, input_path, output_directory)
    print("\nValidation summary")
    print(f"  Documents processed: {len(results)}")
    print(
        "  Text classification coverage: "
        f"{report['coverage']['independent_text_classified_count']}/{len(results)}"
    )
    print(
        "  Likely matches / mismatches / ambiguous: "
        f"{report['automated_comparison']['likely_match_count']} / "
        f"{report['automated_comparison']['likely_mismatch_count']} / "
        f"{report['automated_comparison']['ambiguous_count']}"
    )
    print(
        f"  Noise: {report['noise']['document_count']} "
        f"({report['noise']['rate']:.1%})"
    )
    print(f"  Possible duplicate pairs: {len(report['possible_duplicate_pairs'])}")
    print(f"  Uncertain cases: {report['coverage']['uncertain_case_count']}")
    for output_path in written:
        print(f"  Saved: {output_path}")
    print(f"\n{NO_PERFORMANCE_METRIC_NOTE}")
    return report


def main() -> int:
    try:
        run_pipeline()
    except (
        FileNotFoundError,
        PermissionError,
        ValueError,
        OSError,
        InvalidFileException,
        json.JSONDecodeError,
    ) as exc:
        print(f"Error validating BERTopic assignments: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
