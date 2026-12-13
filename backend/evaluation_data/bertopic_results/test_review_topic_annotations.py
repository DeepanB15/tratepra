from __future__ import annotations

from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook

from review_topic_annotations import _save_decision


def _make_workbook(path: Path) -> None:
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Annotate"
    worksheet.append([
        "document_id",
        "title",
        "topic_id",
        "topic_probability",
        "ai_suggested_topic_label",
        "ai_suggested_relevance",
        "human_topic_label",
        "human_relevant",
        "human_notes",
        "review_status",
    ])
    worksheet.append([
        "doc-1",
        "Article one",
        4,
        0.82,
        "AI suggestion",
        "uncertain",
        None,
        None,
        None,
        "pending",
    ])
    worksheet.append([
        "doc-2",
        "Article two",
        -1,
        0,
        "Another suggestion",
        "no",
        None,
        None,
        None,
        "pending",
    ])
    workbook.save(path)
    workbook.close()


def test_saves_human_decision_to_separate_workbook_without_changing_other_cells(
    tmp_path: Path,
) -> None:
    input_path = tmp_path / "input.xlsx"
    output_path = tmp_path / "reviewed.xlsx"
    _make_workbook(input_path)

    _save_decision(
        "doc-1",
        "AI research",
        "yes",
        "Human compared the title and description with the cluster.",
        input_path,
        output_path,
        confirmed=True,
    )

    source = load_workbook(input_path, data_only=False)
    result = load_workbook(output_path, data_only=False)
    try:
        source_sheet = source["Annotate"]
        result_sheet = result["Annotate"]
        headers = {
            source_sheet.cell(row=1, column=column).value: column
            for column in range(1, source_sheet.max_column + 1)
        }
        human_columns = {
            headers[column]
            for column in ("human_topic_label", "human_relevant", "human_notes", "review_status")
        }

        assert source_sheet.max_row == result_sheet.max_row
        assert source_sheet.max_column == result_sheet.max_column
        for row in range(1, source_sheet.max_row + 1):
            for column in range(1, source_sheet.max_column + 1):
                if row == 2 and column in human_columns:
                    continue
                assert source_sheet.cell(row, column).value == result_sheet.cell(row, column).value

        assert result_sheet.cell(row=2, column=headers["human_topic_label"]).value == "AI research"
        assert result_sheet.cell(row=2, column=headers["human_relevant"]).value == "yes"
        assert (
            result_sheet.cell(row=2, column=headers["human_notes"]).value
            == "Human compared the title and description with the cluster."
        )
        assert result_sheet.cell(row=2, column=headers["review_status"]).value == "reviewed"
    finally:
        source.close()
        result.close()


@pytest.mark.parametrize(
    ("label", "relevance"),
    [("", "yes"), ("Some label", "maybe")],
)
def test_rejects_incomplete_decision_without_creating_output(
    tmp_path: Path,
    label: str,
    relevance: str,
) -> None:
    input_path = tmp_path / "input.xlsx"
    output_path = tmp_path / "reviewed.xlsx"
    _make_workbook(input_path)

    with pytest.raises(ValueError):
        _save_decision(
            "doc-1", label, relevance, "", input_path, output_path, confirmed=True
        )

    assert not output_path.exists()


def test_rejects_unconfirmed_decision_without_creating_output(tmp_path: Path) -> None:
    input_path = tmp_path / "input.xlsx"
    output_path = tmp_path / "reviewed.xlsx"
    _make_workbook(input_path)

    with pytest.raises(ValueError, match="Explicit human confirmation"):
        _save_decision(
            "doc-1", "AI research", "yes", "", input_path, output_path, confirmed=False
        )

    assert not output_path.exists()
