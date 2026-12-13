"""Local, human-in-the-loop review of BERTopic document assignments.

Run locally with: streamlit run review_topic_annotations.py --server.address 127.0.0.1

The app treats AI suggestions as unverified, heuristic guidance. It only writes
human decisions after an explicit confirmation, to a separate output workbook.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException


ANNOTATE_SHEET = "Annotate"
INPUT_NAME = "Tratepra_AI_Assisted_Annotations.xlsx"
OUTPUT_NAME = "Tratepra_Human_Reviewed_Annotations.xlsx"
REQUIRED_COLUMNS = (
    "document_id",
    "title",
    "description",
    "topic_id",
    "ai_suggested_topic_label",
    "ai_suggested_relevance",
)
HUMAN_COLUMNS = ("human_topic_label", "human_relevant", "human_notes")
RELEVANCE_CHOICES = ("yes", "no", "uncertain")
STOP_WORDS = {
    "about", "after", "amid", "and", "are", "for", "from", "how", "into",
    "its", "new", "not", "over", "the", "their", "this", "through", "with",
    "will", "what", "when", "where", "which", "who", "why",
}

CONTENT_CATEGORIES = (
    (
        "Cybersecurity",
        ("cybersecurity", "cyberattack", "cyber attack", "cyber threat",
         "malware", "ransomware", "scam", "phishing", "fraud"),
    ),
    (
        "Healthcare and medicine",
        ("healthcare", "health care", "medical", "hospital", "clinical",
         "doctor", "patient", "cancer", "disease", "diagnosis"),
    ),
    (
        "Education",
        ("education", "school", "student", "classroom", "university",
         "college", "teacher", "learning"),
    ),
    (
        "Finance and markets",
        ("finance", "financial", "stock", "stocks", "investment", "investor",
         "bitcoin", "cryptocurrency", "economy", "market"),
    ),
    (
        "Policy and government",
        ("government", "policy", "regulation", "lawmakers", "legislation",
         "public sector", "president", "congress"),
    ),
    (
        "Developer tools and agents",
        ("developer", "programming", "coding", "software engineer",
         "code assistant", "coding agent", "ai agent", "agentic"),
    ),
    (
        "Cloud and computing infrastructure",
        ("cloud", "data center", "data centre", "gpu", "inference",
         "computing infrastructure", "aws", "sagemaker", "bedrock"),
    ),
    (
        "AI models and releases",
        ("open-source model", "open source model", "model release",
         "releases its model", "releases a model", "language model",
         "model weights", "gemini", "claude", "mistral", "qwen"),
    ),
    (
        "Science and research",
        ("scientific", "research", "study finds", "researchers", "discovery",
         "breakthrough", "journal"),
    ),
    (
        "Business and industry",
        ("business", "enterprise", "company", "companies", "industry",
         "industries", "workforce", "productivity"),
    ),
)


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and pd.isna(value):
        return ""
    return str(value).strip()


def _topic_number(value: Any) -> int | None:
    try:
        return int(float(_text(value)))
    except (TypeError, ValueError):
        return None


def _normalized(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", value).casefold()
    return re.sub(r"[^a-z0-9]+", " ", normalized).strip()


def _document_category(title: str, description: str) -> str | None:
    text = _normalized(f"{title} {description}")
    if len(text.replace(" ", "")) < 12:
        return None
    for category, phrases in CONTENT_CATEGORIES:
        if any(_normalized(phrase) in text for phrase in phrases):
            return category
    if re.search(r"\b(?:ai|a i|artificial intelligence)\b", text):
        return "General AI"
    return None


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


def _keywords_for(row: pd.Series, topic_terms: dict[str, list[str]]) -> tuple[list[str], str]:
    for column in ("topic_keywords", "model_keywords"):
        value = _text(row.get(column))
        if not value:
            continue
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            parsed = None
        if isinstance(parsed, list):
            return [str(term).strip() for term in parsed if str(term).strip()], column
        return [part.strip() for part in re.split(r"[,;|]", value) if part.strip()], column

    topic_id = _topic_number(row.get("topic_id"))
    if topic_id is not None and str(topic_id) in topic_terms:
        return topic_terms[str(topic_id)], "topic_terms.json"
    return [], "unavailable"


def _read_frame(path: Path) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(f"Annotation workbook was not found: {path}")
    frame = pd.read_excel(path, sheet_name=ANNOTATE_SHEET, engine="openpyxl")
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"The {ANNOTATE_SHEET} worksheet is missing columns: {missing}")
    if frame.empty:
        raise ValueError(f"The {ANNOTATE_SHEET} worksheet contains no documents.")
    if frame["document_id"].isna().any() or frame["document_id"].astype(str).duplicated().any():
        raise ValueError("Every document must have a unique, non-empty document_id.")
    return frame


def _cluster_categories(frame: pd.DataFrame, topic_id: int) -> Counter[str]:
    categories: Counter[str] = Counter()
    if topic_id == -1:
        return categories
    for _, peer in frame.iterrows():
        if _topic_number(peer.get("topic_id")) != topic_id:
            continue
        category = _document_category(_text(peer.get("title")), _text(peer.get("description")))
        if category:
            categories[category] += 1
    return categories


def _cluster_warning(categories: Counter[str]) -> str:
    classified = sum(categories.values())
    if classified < 3:
        return (
            "Coherence cannot be assessed reliably: fewer than three documents in "
            "this cluster have classifiable title/description text."
        )
    most_common = categories.most_common()
    dominant_share = most_common[0][1] / classified
    distribution = ", ".join(f"{name} ({count})" for name, count in most_common)
    if len(categories) >= 3 or dominant_share < 0.6:
        return f"Potentially broad or mixed cluster: observed content groups are {distribution}."
    if len(categories) > 1 and dominant_share < 0.75:
        return f"Some topic mixing is visible in the document text: {distribution}."
    return f"Titles/descriptions appear comparatively focused ({distribution}); this is a heuristic."


def _keyword_overlap(title: str, description: str, keywords: list[str]) -> list[str]:
    content_terms = {
        token for token in _normalized(f"{title} {description}").split()
        if len(token) > 3 and token not in STOP_WORDS
    }
    return [
        keyword for keyword in keywords
        if (tokens := {
            token for token in _normalized(keyword).split()
            if len(token) > 3 and token not in STOP_WORDS
        }) and tokens.intersection(content_terms)
    ][:5]


def _assignment_explanation(
    frame: pd.DataFrame,
    row: pd.Series,
    keywords: list[str],
) -> tuple[str, str, str]:
    title = _text(row.get("title"))
    description = _text(row.get("description"))
    topic_id = _topic_number(row.get("topic_id"))
    category = _document_category(title, description)

    if topic_id == -1:
        explanation = (
            "This is a BERTopic noise assignment, so it has no non-noise cluster to "
            "compare with. The title/description still describe the document's subject; "
            "noise status alone is not evidence about the article's subject."
        )
        return "No assigned cluster (noise)", explanation, explanation
    if not title and not description:
        missing_text = "No title or description is available, so assignment fit cannot be judged."
        return "Insufficient text", missing_text, _cluster_warning(Counter())
    if category is None:
        insufficient = (
            "The available title/description do not support a specific content category. "
            "Topic keywords are shown as context only and are not enough to determine relevance."
        )
        categories = _cluster_categories(frame, topic_id) if topic_id is not None else Counter()
        return "Insufficient text", insufficient, _cluster_warning(categories)

    categories = _cluster_categories(frame, topic_id) if topic_id is not None else Counter()
    other_count = sum(categories.values())
    if categories[category]:
        other_count -= 1
        categories[category] -= 1
        if not categories[category]:
            del categories[category]

    if other_count < 2:
        finding = (
            f"The document text suggests {category.lower()}, but too few other "
            "classifiable documents are available in this cluster for a meaningful comparison."
        )
        status = "Uncertain"
    else:
        dominant_category, dominant_count = categories.most_common(1)[0]
        dominant_share = dominant_count / other_count
        if dominant_category == category and dominant_share >= 0.5:
            finding = (
                f"The document text suggests {category.lower()}, which matches the most "
                f"common subject among the other classifiable documents "
                f"({dominant_count}/{other_count}). This is a possible match, not a decision."
            )
            status = "Possible match"
        elif dominant_share >= 0.7:
            finding = (
                f"The document text suggests {category.lower()}, while most other "
                f"classifiable documents concern {dominant_category.lower()} "
                f"({dominant_count}/{other_count}). This apparent mismatch merits human review."
            )
            status = "Possible mismatch"
        else:
            finding = (
                f"The document text suggests {category.lower()}, but the other documents "
                "in this cluster span several content groups. The assignment is uncertain."
            )
            status = "Uncertain"

    overlap = _keyword_overlap(title, description, keywords)
    if overlap:
        finding += (
            " Text also shares these terms with the model keywords: "
            f"{', '.join(overlap)}. Keyword overlap is supporting context only."
        )
    return status, finding, _cluster_warning(_cluster_categories(frame, topic_id))


def _title_core(title: str) -> str:
    core = re.sub(r"\s+[-–—]\s+[^-–—]+$", "", title)
    return _normalized(core)


def _possible_duplicates(
    frame: pd.DataFrame,
    document_id: str,
) -> list[tuple[str, str, str, float]]:
    selected = frame[frame["document_id"].astype(str) == document_id]
    if selected.empty:
        return []
    current = selected.iloc[0]
    current_title = _text(current.get("title"))
    current_core = _title_core(current_title)
    current_tokens = set(current_core.split())
    if not current_core:
        return []

    matches: list[tuple[str, str, str, float]] = []
    for _, candidate in frame.iterrows():
        candidate_id = _text(candidate.get("document_id"))
        if candidate_id == document_id:
            continue
        candidate_title = _text(candidate.get("title"))
        candidate_core = _title_core(candidate_title)
        candidate_tokens = set(candidate_core.split())
        union = current_tokens | candidate_tokens
        token_similarity = len(current_tokens & candidate_tokens) / len(union) if union else 0
        sequence_similarity = SequenceMatcher(None, current_core, candidate_core).ratio()
        similarity = max(token_similarity, sequence_similarity)
        if current_core == candidate_core or similarity >= 0.86:
            reason = "Matching normalized title" if current_core == candidate_core else "High title similarity"
            matches.append((
                candidate_id,
                candidate_title,
                reason,
                similarity,
            ))
    return sorted(matches, key=lambda match: match[3], reverse=True)[:5]


def _save_decision(
    document_id: str,
    label: str,
    relevance: str,
    notes: str,
    input_path: Path,
    output_path: Path,
    confirmed: bool,
) -> None:
    if not confirmed:
        raise ValueError("Explicit human confirmation is required before saving.")
    label = label.strip()
    if not document_id.strip():
        raise ValueError("A document ID is required.")
    if not label:
        raise ValueError("Enter a human topic label before saving.")
    if relevance not in RELEVANCE_CHOICES:
        raise ValueError("Choose yes, no, or uncertain for human relevance.")

    source_path = output_path if output_path.is_file() else input_path
    if not source_path.is_file():
        raise FileNotFoundError(f"Annotation workbook was not found: {source_path}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    file_descriptor, temporary_name = tempfile.mkstemp(
        prefix=".topic-review-",
        suffix=".xlsx",
        dir=output_path.parent,
    )
    os.close(file_descriptor)
    temporary_path = Path(temporary_name)
    workbook = None
    try:
        workbook = load_workbook(source_path)
        if ANNOTATE_SHEET not in workbook.sheetnames:
            raise ValueError(f"Worksheet {ANNOTATE_SHEET!r} was not found.")
        worksheet = workbook[ANNOTATE_SHEET]

        headers: dict[str, int] = {}
        for column_index in range(1, worksheet.max_column + 1):
            value = worksheet.cell(row=1, column=column_index).value
            if value is not None:
                header = str(value).strip()
                if header in headers:
                    raise ValueError(f"Duplicate column header: {header!r}.")
                headers[header] = column_index
        if "document_id" not in headers:
            raise ValueError("The Annotate worksheet has no document_id column.")

        id_column = headers["document_id"]
        rows = [
            row_index
            for row_index in range(2, worksheet.max_row + 1)
            if _text(worksheet.cell(row=row_index, column=id_column).value) == document_id
        ]
        if len(rows) != 1:
            raise ValueError(f"Expected one row for document {document_id!r}; found {len(rows)}.")

        for column in (*HUMAN_COLUMNS, "review_status"):
            if column not in headers:
                new_column = worksheet.max_column + 1
                worksheet.cell(row=1, column=new_column, value=column)
                headers[column] = new_column

        row_index = rows[0]
        worksheet.cell(row=row_index, column=headers["human_topic_label"], value=label)
        worksheet.cell(row=row_index, column=headers["human_relevant"], value=relevance)
        worksheet.cell(row=row_index, column=headers["human_notes"], value=notes.strip())
        worksheet.cell(row=row_index, column=headers["review_status"], value="reviewed")
        workbook.save(temporary_path)
        workbook.close()
        workbook = None

        check_workbook = load_workbook(temporary_path, read_only=True, data_only=False)
        try:
            check_sheet = check_workbook[ANNOTATE_SHEET]
            verified_headers = {
                str(check_sheet.cell(row=1, column=column).value): column
                for column in range(1, check_sheet.max_column + 1)
                if check_sheet.cell(row=1, column=column).value is not None
            }
            verified_row = next(
                row
                for row in range(2, check_sheet.max_row + 1)
                if _text(check_sheet.cell(row=row, column=verified_headers["document_id"]).value)
                == document_id
            )
            saved_values = {
                column: _text(check_sheet.cell(row=verified_row, column=verified_headers[column]).value)
                for column in (*HUMAN_COLUMNS, "review_status")
            }
            expected_values = {
                "human_topic_label": label,
                "human_relevant": relevance,
                "human_notes": notes.strip(),
                "review_status": "reviewed",
            }
            if saved_values != expected_values:
                raise ValueError("Saved workbook verification failed for the human decision.")
        finally:
            check_workbook.close()

        os.replace(temporary_path, output_path)
    except Exception:
        if workbook is not None:
            workbook.close()
        if temporary_path.exists():
            temporary_path.unlink()
        raise


def _show_app() -> None:
    st.set_page_config(page_title="BERTopic Annotation Review", layout="wide")
    st.title("BERTopic human annotation review")
    st.warning(
        "AI suggestions are unverified guidance, not ground truth. Review the available "
        "document text yourself; only the explicitly saved human fields are research decisions."
    )

    folder = Path(__file__).resolve().parent
    input_path = folder / INPUT_NAME
    output_path = folder / OUTPUT_NAME
    try:
        topic_terms = _load_topic_terms(folder / "topic_terms.json")
        frame = _read_frame(output_path if output_path.is_file() else input_path)
    except (FileNotFoundError, ValueError, OSError, InvalidFileException, json.JSONDecodeError) as exc:
        st.error(f"Could not load the annotation workbook: {exc}")
        st.stop()

    status_text = frame.get("review_status", pd.Series("", index=frame.index)).map(_text).str.lower()
    reviewed_count = int((status_text == "reviewed").sum())
    pending_count = len(frame) - reviewed_count
    ai_relevance = frame["ai_suggested_relevance"].map(_text).str.lower()
    ai_labels = frame["ai_suggested_topic_label"].map(_text).str.lower()
    ai_uncertain_count = int(
        (ai_relevance.eq("uncertain") | ai_labels.str.contains("uncertain", regex=False)).sum()
    )
    human_relevance = frame.get("human_relevant", pd.Series("", index=frame.index)).map(_text).str.lower()
    human_uncertain_count = int(((status_text == "reviewed") & human_relevance.eq("uncertain")).sum())

    pending_col, reviewed_col, ai_uncertain_col, human_uncertain_col = st.columns(4)
    pending_col.metric("Pending", pending_count)
    reviewed_col.metric("Reviewed", reviewed_count)
    ai_uncertain_col.metric("AI-suggested uncertain", ai_uncertain_count)
    human_uncertain_col.metric("Human decisions: uncertain", human_uncertain_count)

    topic_ids = sorted(
        {number for number in frame["topic_id"].map(_topic_number) if number is not None}
    )
    with st.sidebar:
        st.caption("Filter documents")
        topic_filter = st.selectbox("Topic ID", ["All topics", *topic_ids])
        review_filter = st.selectbox("Review status", ["Pending", "Reviewed", "All"])
        st.caption(f"Input: `{input_path.name}`")
        st.caption(f"Progress output: `{output_path.name}`")

    filtered = frame.copy()
    if topic_filter != "All topics":
        filtered = filtered[filtered["topic_id"].map(_topic_number) == topic_filter]
    if review_filter == "Pending":
        filtered = filtered[status_text.reindex(filtered.index).ne("reviewed")]
    elif review_filter == "Reviewed":
        filtered = filtered[status_text.reindex(filtered.index).eq("reviewed")]
    if filtered.empty:
        st.info("No documents match these filters.")
        st.stop()

    document_ids = filtered["document_id"].astype(str).tolist()
    if st.session_state.get("selected_document_id") not in document_ids:
        st.session_state["selected_document_id"] = document_ids[0]

    def format_document(document_id: str) -> str:
        matched = filtered[filtered["document_id"].astype(str) == document_id].iloc[0]
        title = _text(matched.get("title")) or "(untitled)"
        return f"Topic {_text(matched.get('topic_id'))} | {title[:100]}"

    st.selectbox(
        "Document",
        document_ids,
        key="selected_document_id",
        format_func=format_document,
    )
    current_id = st.session_state["selected_document_id"]
    current_position = document_ids.index(current_id)
    previous_col, position_col, next_col = st.columns([1, 3, 1])
    if previous_col.button("Previous", disabled=current_position == 0):
        st.session_state["selected_document_id"] = document_ids[current_position - 1]
        st.rerun()
    position_col.write(f"Document {current_position + 1} of {len(document_ids)} matching filters")
    if next_col.button("Next", disabled=current_position == len(document_ids) - 1):
        st.session_state["selected_document_id"] = document_ids[current_position + 1]
        st.rerun()

    row = frame[frame["document_id"].astype(str) == current_id].iloc[0]
    topic_id = _topic_number(row.get("topic_id"))
    keywords, keyword_source = _keywords_for(row, topic_terms)
    title = _text(row.get("title"))
    description = _text(row.get("description"))
    topic_probability = _text(row.get("topic_probability")) or "Unavailable"
    current_status = _text(row.get("review_status")) or "pending"

    st.subheader(title or "Untitled document")
    st.caption(f"Document ID: {current_id} | Review status: {current_status}")
    if description:
        st.write("**Description**")
        st.write(description)
    else:
        st.info("No description is available. Do not infer missing article content.")

    with st.expander("Stored document text"):
        normalized_text = _text(row.get("normalized_text"))
        st.write(normalized_text or "No normalized text is stored.")
        st.caption("No external article text is fetched; the review uses workbook content only.")

    details_left, details_right = st.columns(2)
    with details_left:
        st.markdown("**BERTopic assignment**")
        st.write(f"Topic ID: `{topic_id if topic_id is not None else 'Unavailable'}`")
        st.write(f"Topic probability: `{topic_probability}`")
        st.write(f"Model keywords ({keyword_source}): {', '.join(keywords) if keywords else 'Unavailable'}")
    with details_right:
        st.markdown("**AI suggestions (not human decisions)**")
        st.write(f"Suggested topic label: {_text(row.get('ai_suggested_topic_label')) or 'Unavailable'}")
        st.write(f"Suggested relevance: {_text(row.get('ai_suggested_relevance')) or 'Unavailable'}")

    finding, explanation, cluster_warning = _assignment_explanation(frame, row, keywords)
    st.markdown(f"**Text-to-cluster check: {finding}**")
    st.write(explanation)
    st.info(cluster_warning)

    duplicates = _possible_duplicates(frame, current_id)
    st.markdown("**Possible duplicate or syndicated articles**")
    if duplicates:
        for duplicate_id, duplicate_title, reason, similarity in duplicates:
            st.write(
                f"- {reason} ({similarity:.0%}): {duplicate_title} "
                f"(document `{duplicate_id}`)"
            )
        st.caption("Title similarity is only a lead for human checking; it does not prove syndication.")
    else:
        st.write("No strong title-similarity match found among the workbook documents.")

    existing_label = _text(row.get("human_topic_label"))
    existing_relevance = _text(row.get("human_relevant")).lower()
    label_key = f"human_label_{current_id}"
    relevance_key = f"human_relevance_{current_id}"
    notes_key = f"human_notes_{current_id}"
    st.session_state.setdefault(label_key, existing_label)
    st.session_state.setdefault(
        relevance_key,
        existing_relevance if existing_relevance in RELEVANCE_CHOICES else "Select...",
    )
    st.session_state.setdefault(notes_key, _text(row.get("human_notes")))

    if st.button("Copy AI suggestions into decision fields as a draft"):
        suggested_label = _text(row.get("ai_suggested_topic_label"))
        suggested_relevance = _text(row.get("ai_suggested_relevance")).lower()
        if suggested_label:
            st.session_state[label_key] = suggested_label
        if suggested_relevance in RELEVANCE_CHOICES:
            st.session_state[relevance_key] = suggested_relevance
        st.info("Copied as a draft only. Review it and explicitly save a human decision.")
        st.rerun()

    with st.form(key=f"review_form_{current_id}"):
        st.text_input("Human topic label", key=label_key)
        st.selectbox(
            "Human relevance",
            ["Select...", *RELEVANCE_CHOICES],
            key=relevance_key,
        )
        st.text_area("Human notes", key=notes_key)
        confirmed = st.checkbox(
            "I reviewed the document content and explicitly confirm this human decision."
        )
        submitted = st.form_submit_button("Save human decision")

    if submitted:
        label = st.session_state[label_key].strip()
        relevance = st.session_state[relevance_key]
        if not confirmed:
            st.error("Confirm that you reviewed the content before saving.")
        elif not label:
            st.error("Enter a human topic label before saving.")
        elif relevance not in RELEVANCE_CHOICES:
            st.error("Choose yes, no, or uncertain for human relevance.")
        else:
            try:
                _save_decision(
                    current_id,
                    label,
                    relevance,
                    st.session_state[notes_key],
                    input_path,
                    output_path,
                    confirmed=confirmed,
                )
            except (OSError, ValueError, KeyError, InvalidFileException) as exc:
                st.error(f"Could not save this decision: {exc}")
            else:
                st.success(
                    f"Human decision saved to {output_path.name}; this document is now reviewed."
                )
                st.rerun()


if __name__ == "__main__":
    _show_app()
