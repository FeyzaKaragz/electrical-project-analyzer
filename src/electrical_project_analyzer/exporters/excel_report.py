from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.worksheet import Worksheet

from electrical_project_analyzer.domain.bom import BomItem
from electrical_project_analyzer.drawing.candidate_analysis import (
    CandidateAnalysisReport,
)

HEADER_FILL = PatternFill(
    fill_type="solid",
    fgColor="D9EAF7",
)

TITLE_FONT = Font(
    bold=True,
    size=14,
)

HEADER_FONT = Font(
    bold=True,
)


def export_pdf_analysis_report(
    output_path: Path,
    report: CandidateAnalysisReport,
    bom: list[BomItem],
) -> None:
    workbook = Workbook()

    summary_sheet = workbook.active
    summary_sheet.title = "Summary"

    _write_summary_sheet(
        summary_sheet,
        report,
        bom,
    )

    bom_sheet = workbook.create_sheet("BOM")
    _write_bom_sheet(
        bom_sheet,
        bom,
    )

    review_sheet = workbook.create_sheet("Review Required")
    _write_review_required_sheet(
        review_sheet,
        report,
    )

    duplicate_sheet = workbook.create_sheet("Duplicate Tags")
    _write_duplicate_tags_sheet(
        duplicate_sheet,
        report,
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    workbook.save(output_path)


def _write_summary_sheet(
    sheet: Worksheet,
    report: CandidateAnalysisReport,
    bom: list[BomItem],
) -> None:
    sheet["A1"] = "PDF Analysis Summary"
    sheet["A1"].font = TITLE_FONT

    rows = [
        ("Total Candidates", report.total_candidates),
        ("Valid Candidates", len(report.valid_candidates)),
        (
            "Unique Valid Candidates",
            len(report.unique_valid_candidates),
        ),
        (
            "Review Required Candidates",
            len(report.review_required_candidates),
        ),
        ("Duplicate Tags", len(report.duplicate_tag_counts)),
        ("BOM Rows", len(bom)),
    ]

    start_row = 3

    for index, row in enumerate(
        rows,
        start=start_row,
    ):
        sheet.cell(
            row=index,
            column=1,
            value=row[0],
        )
        sheet.cell(
            row=index,
            column=2,
            value=row[1],
        )

    _format_sheet(sheet)


def _write_bom_sheet(
    sheet: Worksheet,
    bom: list[BomItem],
) -> None:
    headers = [
        "Manufacturer",
        "Model",
        "Category",
        "Description",
        "Quantity",
    ]

    _write_headers(
        sheet,
        headers,
    )

    for row_index, item in enumerate(
        bom,
        start=2,
    ):
        sheet.cell(row=row_index, column=1, value=item.manufacturer)
        sheet.cell(row=row_index, column=2, value=item.model)
        sheet.cell(row=row_index, column=3, value=item.category.value)
        sheet.cell(row=row_index, column=4, value=item.description)
        sheet.cell(row=row_index, column=5, value=item.quantity)

    _format_sheet(sheet)


def _write_review_required_sheet(
    sheet: Worksheet,
    report: CandidateAnalysisReport,
) -> None:
    headers = [
        "Tag",
        "Manufacturer",
        "Model",
        "Confidence",
        "Page",
        "Reason",
    ]

    _write_headers(
        sheet,
        headers,
    )

    for row_index, candidate in enumerate(
        report.review_required_candidates,
        start=2,
    ):
        sheet.cell(row=row_index, column=1, value=candidate.tag)
        sheet.cell(
            row=row_index,
            column=2,
            value=candidate.manufacturer,
        )
        sheet.cell(row=row_index, column=3, value=candidate.model)
        sheet.cell(row=row_index, column=4, value=candidate.confidence)
        sheet.cell(
            row=row_index,
            column=5,
            value=candidate.source_text.page_number,
        )
        sheet.cell(
            row=row_index,
            column=6,
            value=_get_review_reason(candidate),
        )

    _format_sheet(sheet)


def _write_duplicate_tags_sheet(
    sheet: Worksheet,
    report: CandidateAnalysisReport,
) -> None:
    headers = [
        "Tag",
        "Count",
    ]

    _write_headers(
        sheet,
        headers,
    )

    for row_index, item in enumerate(
        sorted(report.duplicate_tag_counts.items()),
        start=2,
    ):
        tag, count = item

        sheet.cell(row=row_index, column=1, value=tag)
        sheet.cell(row=row_index, column=2, value=count)

    _format_sheet(sheet)


def _write_headers(
    sheet: Worksheet,
    headers: list[str],
) -> None:
    for column_index, header in enumerate(
        headers,
        start=1,
    ):
        cell = sheet.cell(
            row=1,
            column=column_index,
            value=header,
        )

        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(
            horizontal="center",
        )


def _format_sheet(
    sheet: Worksheet,
) -> None:
    sheet.freeze_panes = "A2"

    for column_cells in sheet.columns:
        max_length = 0
        column_letter = column_cells[0].column_letter

        for cell in column_cells:
            if cell.value is None:
                continue

            max_length = max(
                max_length,
                len(str(cell.value)),
            )

        sheet.column_dimensions[column_letter].width = min(
            max_length + 2,
            40,
        )


def _get_review_reason(
    candidate,
) -> str:
    reasons: list[str] = []

    if candidate.manufacturer is None:
        reasons.append("Missing manufacturer")

    if candidate.model is None:
        reasons.append("Missing model")

    if candidate.confidence < 1.0:
        reasons.append("Low confidence")

    return ", ".join(reasons)
