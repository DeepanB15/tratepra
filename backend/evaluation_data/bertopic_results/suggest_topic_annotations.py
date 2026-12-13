"""Create a separate workbook with rule-assisted BERTopic annotation suggestions.

Suggestions are based on the document title and description, not ground truth.
Every suggestion must be reviewed by a human before research use.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from copy import copy
from pathlib import Path
from typing import Iterable

import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException


WORKBOOK_NAME = "Tratepra_Human_Topic_Validation_Workbook.xlsx"
OUTPUT_NAME = "Tratepra_AI_Assisted_Annotations.xlsx"
ANNOTATE_SHEET = "Annotate"
INSTRUCTIONS_SHEET = "Instructions"
SUGGESTION_COLUMNS = (
    "ai_suggested_topic_label",
    "ai_suggested_relevance",
    "review_status",
)
HUMAN_COLUMNS = ("human_topic_label", "human_relevant", "human_notes")
EXPECTED_COLUMNS = ("document_id", "title", "description", "topic_id")

# These broad groups describe the current BERTopic output and its associated
# topic_terms.json. They are only used to compare a document with its assignment.
TOPIC_GROUPS = {
    0: "ai_society",
    1: "technology_guides",
    2: "applied_ai",
    3: "ai_infrastructure",
    4: "ai_business",
    5: "ai_advances",
    6: "ai_finance",
    7: "model_releases",
    8: "cybersecurity",
    9: "ai_general",
    10: "ai_agents",
    11: "cloud_ai",
    12: "ai_policy",
    13: "developer_tools",
    14: "public_sector_ai",
    15: "ai_products",
}

TOPIC_COMPATIBILITY = {
    "ai_society": {
        "ai_society", "ai_ethics", "ai_education", "ai_research",
        "ai_policy", "ai_general",
    },
    "technology_guides": {
        "technology_guides", "developer_tools", "cybersecurity",
        "ai_infrastructure", "ai_products",
    },
    "applied_ai": {
        "applied_ai", "ai_healthcare", "ai_research", "ai_education",
        "public_sector_ai", "ai_business",
    },
    "ai_infrastructure": {
        "ai_infrastructure", "cloud_ai", "developer_tools", "ai_products",
    },
    "ai_business": {
        "ai_business", "ai_finance", "ai_general", "ai_policy",
        "ai_products", "ai_society",
    },
    "ai_advances": {
        "ai_advances", "ai_research", "ai_healthcare", "ai_general",
        "ai_business",
    },
    "ai_finance": {"ai_finance", "ai_business"},
    "model_releases": {"model_releases", "ai_agents", "ai_products"},
    "cybersecurity": {"cybersecurity"},
    "ai_general": {
        "ai_general", "ai_society", "ai_ethics", "ai_policy",
        "ai_business", "ai_advances",
    },
    "ai_agents": {"ai_agents", "developer_tools", "model_releases", "ai_products"},
    "cloud_ai": {"cloud_ai", "ai_infrastructure", "ai_products", "developer_tools"},
    "ai_policy": {"ai_policy", "ai_society", "ai_business", "public_sector_ai"},
    "developer_tools": {"developer_tools", "ai_agents", "ai_products", "ai_infrastructure"},
    "public_sector_ai": {
        "public_sector_ai", "ai_policy", "applied_ai", "ai_research",
    },
    "ai_products": {
        "ai_products", "developer_tools", "ai_agents", "model_releases",
        "ai_infrastructure", "technology_guides",
    },
}

UNCERTAIN_LABEL = "Uncertain - insufficient document detail"


def _has_any(text: str, phrases: Iterable[str]) -> bool:
    return any(phrase in text for phrase in phrases)


def classify_document(title: str, description: str) -> tuple[str, str] | None:
    """Return a concise label and category when the document text is informative."""
    title_text = "" if pd.isna(title) else str(title).strip()
    description_text = "" if pd.isna(description) else str(description).strip()
    text = f"{title_text} {description_text}".lower()
    if len(re.sub(r"[^a-z]", "", text)) < 12:
        return None

    # Disambiguate the film title "A.I. — Artificial Intelligence" from AI news.
    if _has_any(text, ("steelbook", "film re-release", "movie re-release")):
        return "Film re-release: A.I. Artificial Intelligence", "non_ai"

    if _has_any(text, (
        "ethereum", "bitcoin", "cryptocurrency", "crypto price",
    )):
        return "Cryptocurrency prices and markets", "non_ai"

    if _has_any(text, (
        "domain extensions", "domain extension", "web hosting",
        "hosting for developers",
    )):
        if _has_any(text, ("domain extension", "domain extensions")):
            return "Startup website domains", "non_ai"
        return "Web hosting for developers", "non_ai"

    if _has_any(text, (
        "software engineer skills", "computer science degree",
        "programming certifications", "programming certification",
    )):
        return "Software engineering and computer science careers", "technology_guides"

    if _has_any(text, (
        "shoppingtown", "developer who returns to tackle",
    )):
        return "Local real-estate redevelopment", "non_ai"

    if _has_any(text, ("ict awards", "technology awards")):
        return "Information and communications technology awards", "non_ai"

    if _has_any(text, (
        "cyberattack", "cybersecurity", "cyber threat", "cyber defense",
        "cybersecurity agents", "ai-powered scams", "ai powered scams",
        "scam detection", "holiday shopping scams", "fraud with new ai",
        "attack trends", "cyberattacks",
    )):
        return "AI cybersecurity threats and defenses", "cybersecurity"

    if _has_any(text, (
        "clinical", "healthcare", "health care", "medical", "hospital",
        "parkinson", "cancer", "diagnostic", "antibiotic", "disease",
        "doctors", "bladder", "orthopedic", "discharge notes",
    )):
        return "AI in healthcare and medical research", "ai_healthcare"

    if _has_any(text, (
        "education", "schoolwork", "school", "classroom", "student",
        "university", "college", "degree", "exam", "parents should know",
        "children turn to artificial intelligence",
    )):
        return "AI in education and learning", "ai_education"

    if _has_any(text, (
        "stock", "stocks", "investment", "investments", "finance",
        "financial", "asset management", "ipo", "share price", "market",
        "tokenomics", "budgeting", "economic", "economy", "profit",
        "revenue growth", "labor market", "labour market",
    )):
        return "AI, finance, and investment", "ai_finance"

    if _has_any(text, (
        "regulation", "regulating", "governance", "ordinance", "legislation",
        "human rights", "deterrence strategy", "ai strategy", "policy",
        "presidential election", "apec", "congress", "caucus",
        "government", "public good",
    )):
        return "AI policy, governance, and public affairs", "ai_policy"

    if _has_any(text, (
        "ai agent", "ai agents", "agentic", "coding agent", "coding agents",
        "software engineer", "ai coder", "ai coding", "vibe coding",
        "developer tools", "developer tool", "programming",
        "software engineering", "code cli",
    )):
        return "AI agents and developer tools", "developer_tools"

    if _has_any(text, (
        "aws", "amazon sagemaker", "amazon bedrock", "google cloud",
        "cloudflare", "cloud infrastructure", "gpu", "tpu", "inference",
        "data center", "data centres", "computing infrastructure",
        "infrastructure observability", "cloud",
    )):
        return "Cloud and AI computing infrastructure", "ai_infrastructure"

    if _has_any(text, (
        "open-source model", "open source model", "open-weight model",
        "open weight model", "open-sources the", "open-sources", "model release",
        "releases its", "releases weights", "launches", "new model",
        "models in 2026", "models in 2027", "model leaderboard",
        "fine-tuning", "fine tuning", "qwen", "mistral", "claude",
        "gemini", "muse ember", "hy4", "clairic",
    )):
        return "AI model releases and capabilities", "model_releases"

    if _has_any(text, (
        "scientific discovery", "scientific discoveries", "science",
        "research", "breakthrough", "discoveries", "inference",
        "causal inference", "earth science", "engineering biology",
        "data availability",
    )):
        return "AI research and scientific advances", "ai_research"

    if _has_any(text, (
        "artificial intelligence and the economy", "ai economics",
        "ai economics", "business", "industries adopting",
        "enterprise ai", "at scale", "business protected",
        "business internationally competitive", "customer experience",
        "ai market", "traditional industries",
    )):
        return "AI adoption in business and the economy", "ai_business"

    if _has_any(text, (
        "human", "ethic", "moral", "consciousness", "human rights",
        "violence against children", "social", "religious", "risks and",
        "risks of artificial intelligence", "humanizing",
    )):
        return "AI ethics and societal impacts", "ai_ethics"

    if _has_any(text, (
        "careers", "career", "skills", "certifications", "tech jobs",
        "technology trends", "technology trend", "best apps",
        "top apps", "trends to watch", "most popular",
        "top strategic technology trends", "best programming languages",
    )):
        return "Technology trends, skills, and career guides", "technology_guides"

    if _has_any(text, (
        "artificial intelligence", "ai ", " ai", "a.i.", "artificial-intelligence",
    )):
        return "General artificial intelligence news and developments", "ai_general"

    return None


def _topic_group(topic_id: object, topic_terms: list[str]) -> str | None:
    text = " ".join(topic_terms).lower()
    if _has_any(text, ("cyberattack", "cybersecurity")):
        return "cybersecurity"
    if _has_any(text, ("cloud", "gpu", "inference", "infrastructure")):
        return "ai_infrastructure"
    if _has_any(text, ("agent", "coding", "developer tools")):
        return "developer_tools"
    if _has_any(text, ("model", "models", "releases", "weights")):
        return "model_releases"
    if _has_any(text, ("systems", "production", "use ai", "discovery")):
        return "applied_ai"
    if _has_any(text, ("stock", "finance", "financial")):
        return "ai_finance"
    if _has_any(text, ("gov", "department")):
        return "public_sector_ai"
    if _has_any(text, ("governance", "policy", "apec", "department", "gov")):
        return "ai_policy"
    if _has_any(text, ("business", "economic", "economy")):
        return "ai_business"
    if _has_any(text, ("breakthrough", "discoveries", "science")):
        return "ai_advances"
    if _has_any(text, ("technology", "trends", "apps", "career")):
        return "technology_guides"
    if _has_any(text, ("artificial intelligence", "intelligence", "ai")):
        if _has_any(text, ("science", "discoveries", "university", "ethic")):
            return "ai_society"
        if _has_any(text, ("systems", "governance", "production", "discovery")):
            return "applied_ai"
        if _has_any(text, ("breakthrough", "everyday", "anthropic")):
            return "ai_advances"
        if _has_any(text, ("business", "advantage", "scams")):
            return "ai_business"
        return "ai_general"

    try:
        normalized_id = int(topic_id)
    except (TypeError, ValueError):
        normalized_id = None
    if normalized_id in TOPIC_GROUPS:
        return TOPIC_GROUPS[normalized_id]
    return None


def _split_keywords(value: object) -> list[str]:
    if isinstance(value, (list, tuple, set)):
        return [str(item).strip() for item in value if str(item).strip()]
    if pd.isna(value):
        return []
    text = str(value).strip()
    if not text:
        return []
    if text.startswith("["):
        try:
            parsed = json.loads(text.replace("'", '"'))
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if str(item).strip()]
        except (json.JSONDecodeError, TypeError):
            pass
    return [part.strip() for part in re.split(r"[,;|]", text) if part.strip()]


def suggest_record(
    row: pd.Series,
    topic_terms_by_id: dict[str, list[str]],
    keyword_columns: list[str],
) -> tuple[str, str]:
    suggestion = classify_document(row.get("title", ""), row.get("description", ""))
    if suggestion is None:
        label = UNCERTAIN_LABEL
        document_group = None
    else:
        label, document_group = suggestion

    try:
        topic_id = int(row.get("topic_id"))
    except (TypeError, ValueError):
        topic_id = None

    if topic_id == -1:
        return label, "no"
    if document_group is None:
        return label, "uncertain"

    assigned_terms: list[str] = []
    for column in keyword_columns:
        assigned_terms.extend(_split_keywords(row.get(column)))
    if not assigned_terms and topic_id is not None:
        assigned_terms = topic_terms_by_id.get(str(topic_id), [])

    assigned_group = _topic_group(topic_id, assigned_terms)
    if assigned_group is None:
        return label, "uncertain"
    if document_group in TOPIC_COMPATIBILITY.get(assigned_group, set()):
        return label, "yes"
    return label, "no"


def _cell_text(value: object) -> str:
    return "" if pd.isna(value) else str(value).strip()


def create_suggestions() -> Path:
    script_dir = Path(__file__).resolve().parent
    input_path = script_dir / WORKBOOK_NAME
    output_path = script_dir / OUTPUT_NAME
    terms_path = script_dir / "topic_terms.json"

    if not input_path.is_file():
        raise FileNotFoundError(f"Input workbook was not found: {input_path}")

    print(f"Reading {input_path}")
    frame = pd.read_excel(
        input_path,
        sheet_name=ANNOTATE_SHEET,
        engine="openpyxl",
    )
    missing_columns = [column for column in EXPECTED_COLUMNS if column not in frame]
    if missing_columns:
        raise ValueError(f"Annotate sheet is missing required columns: {missing_columns}")
    if frame.empty:
        raise ValueError("The Annotate worksheet has no document rows.")

    topic_terms_by_id: dict[str, list[str]] = {}
    if terms_path.is_file():
        with terms_path.open("r", encoding="utf-8") as terms_file:
            loaded_terms = json.load(terms_file)
        if isinstance(loaded_terms, dict):
            topic_terms_by_id = {
                str(topic_id): _split_keywords(terms)
                for topic_id, terms in loaded_terms.items()
            }

    keyword_columns = [
        column for column in ("topic_keywords", "model_keywords") if column in frame
    ]

    labels: list[str] = []
    relevance: list[str] = []
    print(f"Suggesting annotations for {len(frame)} documents...")
    for index, row in frame.iterrows():
        label, relevant = suggest_record(row, topic_terms_by_id, keyword_columns)
        labels.append(label)
        relevance.append(relevant)
        if (index + 1) % 25 == 0 or index + 1 == len(frame):
            print(f"  Processed {index + 1}/{len(frame)} documents")

    workbook = load_workbook(input_path)
    if ANNOTATE_SHEET not in workbook.sheetnames:
        raise ValueError(f"Worksheet {ANNOTATE_SHEET!r} was not found.")
    worksheet = workbook[ANNOTATE_SHEET]

    headers: dict[str, int] = {}
    for column_index in range(1, worksheet.max_column + 1):
        header_value = worksheet.cell(row=1, column=column_index).value
        if header_value is not None:
            headers[str(header_value)] = column_index

    if len(headers) != len([cell for cell in worksheet[1] if cell.value is not None]):
        raise ValueError("The Annotate worksheet has duplicate column headers.")

    for column_name in SUGGESTION_COLUMNS:
        if column_name not in headers:
            new_column = worksheet.max_column + 1
            worksheet.cell(row=1, column=new_column, value=column_name)
            if new_column > 1:
                source_header = worksheet.cell(row=1, column=new_column - 1)
                worksheet.cell(row=1, column=new_column)._style = copy(source_header._style)
                worksheet.cell(row=1, column=new_column).number_format = source_header.number_format
            headers[column_name] = new_column

    original_human_values = {
        column: frame[column].tolist()
        for column in HUMAN_COLUMNS
        if column in frame
    }
    for data_index, (label, relevant) in enumerate(zip(labels, relevance), start=2):
        worksheet.cell(row=data_index, column=headers["ai_suggested_topic_label"], value=label)
        worksheet.cell(row=data_index, column=headers["ai_suggested_relevance"], value=relevant)
        review_cell = worksheet.cell(row=data_index, column=headers["review_status"])
        if not _cell_text(review_cell.value):
            review_cell.value = "pending"

    if INSTRUCTIONS_SHEET in workbook.sheetnames:
        instructions = workbook[INSTRUCTIONS_SHEET]
        disclaimer = (
            "AI-generated suggestions only, not ground truth. Every suggestion must "
            "be reviewed and accepted or corrected by a human before use in research evaluation."
        )
        disclaimer_row = instructions.max_row + 1
        instructions.cell(row=disclaimer_row, column=1, value="AI-assisted suggestions")
        instructions.cell(row=disclaimer_row, column=2, value=disclaimer)

    workbook.save(output_path)

    output_frame = pd.read_excel(
        output_path,
        sheet_name=ANNOTATE_SHEET,
        engine="openpyxl",
    )
    if len(output_frame) != len(frame):
        raise ValueError("Output validation failed: document row count changed.")
    for column in ("document_id", "topic_id", "topic_probability", *HUMAN_COLUMNS):
        if column not in frame:
            continue
        if column not in output_frame or not frame[column].equals(output_frame[column]):
            raise ValueError(f"Output validation failed: original column {column!r} changed.")
    if any(column not in output_frame for column in SUGGESTION_COLUMNS):
        raise ValueError("Output validation failed: suggestion columns are missing.")

    label_counts = Counter(labels)
    uncertain_rows = [
        (str(row.get("document_id", "")), str(row.get("title", "")))
        for (_, row), label, relevant in zip(frame.iterrows(), labels, relevance)
        if label == UNCERTAIN_LABEL or relevant == "uncertain"
    ]
    print(f"\nSaved: {output_path}")
    print(f"Documents: {len(frame)}")
    print("Suggested labels:")
    for label, count in sorted(label_counts.items(), key=lambda item: (-item[1], item[0])):
        print(f"  {label}: {count}")
    print(f"Uncertain records: {len(uncertain_rows)}")
    for document_id, title in uncertain_rows:
        print(f"  {document_id}: {title}")
    print(
        "\nReminder: AI-generated suggestions only, not ground truth. "
        "A human must review every suggestion before research use."
    )
    return output_path


def main() -> int:
    try:
        create_suggestions()
    except (FileNotFoundError, PermissionError, ValueError, InvalidFileException, OSError) as exc:
        print(f"Error creating assisted annotation workbook: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
