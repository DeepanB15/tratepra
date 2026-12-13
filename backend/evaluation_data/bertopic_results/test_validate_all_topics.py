from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from openpyxl import Workbook, load_workbook

from validate_all_topics import (
    build_results,
    classify_document,
    find_duplicate_pairs,
    run_pipeline,
)


def _frame(rows: list[dict[str, object]]) -> pd.DataFrame:
    return pd.DataFrame(rows)


def test_missing_document_text_is_reported_as_ambiguous() -> None:
    result = classify_document(None, "")

    assert result.status == "ambiguous"
    assert result.subject == "Ambiguous"
    assert "both empty" in result.evidence


def test_noise_assignments_are_flagged_without_comparing_to_a_cluster() -> None:
    documents = _frame(
        [
            {
                "document_id": "noise-1",
                "title": "Bitcoin prices move across cryptocurrency markets",
                "description": "Cryptocurrency and bitcoin prices fluctuate.",
                "topic_id": -1,
            },
            {
                "document_id": "cluster-1",
                "title": "Google Cloud expands GPU computing infrastructure",
                "description": "Google Cloud infrastructure adds new GPU capacity.",
                "topic_id": 3,
            },
        ]
    )

    results, report = build_results(documents)

    noise = results.loc[results["document_id"] == "noise-1"].iloc[0]
    assert noise["independent_validation_status"] == "noise"
    assert "no cluster assignment" in noise["validation_explanation"]
    assert report["noise"]["document_count"] == 1


def test_duplicate_titles_with_publisher_suffixes_are_flagged() -> None:
    documents = _frame(
        [
            {"document_id": "copy-a", "title": "New AI model launches - Publisher A"},
            {"document_id": "copy-b", "title": "New AI model launches - Publisher B"},
        ]
    )

    pairs = find_duplicate_pairs(documents)

    assert len(pairs) == 1
    assert {pairs[0]["document_id_1"], pairs[0]["document_id_2"]} == {"copy-a", "copy-b"}
    assert "title cores match" in pairs[0]["evidence"]


def test_suggestions_do_not_influence_independent_text_classification() -> None:
    base = {
        "document_id": "doc-1",
        "title": "AI agents help developers automate software coding",
        "description": "Coding agents assist software developers.",
        "topic_id": 13,
        "ai_suggested_topic_label": "Unrelated suggestion A",
    }
    with_suggestion_a, _ = build_results(_frame([base]))
    base["ai_suggested_topic_label"] = "Unrelated suggestion B"
    with_suggestion_b, _ = build_results(_frame([base]))

    assert (
        with_suggestion_a.iloc[0]["independent_subject"]
        == with_suggestion_b.iloc[0]["independent_subject"]
    )
    assert (
        with_suggestion_a.iloc[0]["independent_evidence"]
        == with_suggestion_b.iloc[0]["independent_evidence"]
    )


def test_output_exports_preserve_source_workbook_and_annotations(tmp_path: Path) -> None:
    source_path = tmp_path / "source.xlsx"
    output_directory = tmp_path / "results"
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Annotate"
    worksheet.append(
        [
            "document_id",
            "title",
            "description",
            "topic_id",
            "topic_probability",
            "model_keywords",
            "human_topic_label",
            "human_relevant",
            "human_notes",
            "ai_suggested_topic_label",
        ]
    )
    worksheet.append(
        [
            "doc-1",
            "AI agent coding tools for developers",
            "AI agents automate developer coding tools.",
            13,
            0.81,
            None,
            "Existing human label",
            "yes",
            "Keep this note",
            "AI-only suggestion",
        ]
    )
    worksheet.append(
        [
            "doc-2",
            "Bitcoin price changes across cryptocurrency markets",
            "Cryptocurrency prices and bitcoin markets.",
            -1,
            0,
            "NOISE",
            None,
            None,
            None,
            "Another AI-only suggestion",
        ]
    )
    instructions = workbook.create_sheet("Instructions")
    instructions["A1"] = "Original instruction cell"
    workbook.save(source_path)
    workbook.close()

    before = load_workbook(source_path, data_only=False)
    before_values = {
        sheet_name: [
            [cell.value for cell in row]
            for row in before[sheet_name].iter_rows()
        ]
        for sheet_name in before.sheetnames
    }
    before.close()

    report = run_pipeline(source_path, output_directory, expected_count=2)

    after = load_workbook(source_path, data_only=False)
    try:
        assert after.sheetnames == ["Annotate", "Instructions"]
        assert {
            sheet_name: [
                [cell.value for cell in row]
                for row in after[sheet_name].iter_rows()
            ]
            for sheet_name in after.sheetnames
        } == before_values
    finally:
        after.close()

    results_book = load_workbook(
        output_directory / "independent_validation_results.xlsx",
        data_only=False,
    )
    try:
        assert "IndependentValidation" in results_book.sheetnames
        assert "ValidationReport" in results_book.sheetnames
        output_sheet = results_book["IndependentValidation"]
        headers = {
            output_sheet.cell(1, column).value: column
            for column in range(1, output_sheet.max_column + 1)
        }
        assert output_sheet.max_row == 3
        assert output_sheet.cell(2, headers["human_topic_label"]).value == "Existing human label"
        assert output_sheet.cell(2, headers["human_notes"]).value == "Keep this note"
        assert output_sheet.cell(2, headers["ai_suggested_topic_label"]).value == "AI-only suggestion"
        assert output_sheet.cell(3, headers["independent_validation_status"]).value == "noise"
    finally:
        results_book.close()

    csv_result = pd.read_csv(output_directory / "independent_validation_results.csv")
    json_report = json.loads(
        (output_directory / "independent_validation_report.json").read_text(encoding="utf-8")
    )
    assert len(csv_result) == 2
    assert report["dataset"]["document_count"] == 2
    assert report["dataset"]["input_workbook"] == "source.xlsx"
    assert report["dataset"]["expected_document_count"] == 2
    assert report["dataset"]["all_expected_documents_processed"] is True
    assert json_report["dataset"]["ai_suggestion_fields_used_as_answers"] is False
    assert json_report["dataset"]["random_sampling_used"] is False
