from pathlib import Path

from openpyxl import load_workbook

from electrical_project_analyzer.domain.bom import BomItem
from electrical_project_analyzer.domain.equipment import EquipmentCategory
from electrical_project_analyzer.drawing.candidate_analysis import (
    analyze_candidates,
)
from electrical_project_analyzer.drawing.drawing_text import DrawingText
from electrical_project_analyzer.drawing.equipment_candidate import (
    EquipmentCandidate,
)
from electrical_project_analyzer.exporters.excel_report import (
    export_pdf_analysis_report,
)


def test_export_pdf_analysis_report(
    tmp_path: Path,
) -> None:
    source_text = DrawingText(
        text="-Q1",
        page_number=1,
        x0=100,
        y0=100,
        x1=120,
        y1=110,
    )

    valid_candidate = EquipmentCandidate(
        tag="-Q1",
        source_text=source_text,
        manufacturer="ABB",
        model="S203-C32",
        confidence=1.0,
    )

    review_candidate = EquipmentCandidate(
        tag="-K1",
        source_text=source_text,
        manufacturer="ABB",
        model=None,
        confidence=0.65,
    )

    report = analyze_candidates(
        [
            valid_candidate,
            review_candidate,
        ],
        min_confidence=1.0,
    )

    bom = [
        BomItem(
            manufacturer="ABB",
            model="S203-C32",
            category=EquipmentCategory.MCB,
            description=None,
            quantity=1,
        )
    ]

    output_path = tmp_path / "report.xlsx"

    export_pdf_analysis_report(
        output_path=output_path,
        report=report,
        bom=bom,
    )

    workbook = load_workbook(output_path)

    assert "Summary" in workbook.sheetnames
    assert "BOM" in workbook.sheetnames
    assert "Review Required" in workbook.sheetnames
    assert "Duplicate Tags" in workbook.sheetnames

    bom_sheet = workbook["BOM"]

    assert bom_sheet["A2"].value == "ABB"
    assert bom_sheet["B2"].value == "S203-C32"
    assert bom_sheet["E2"].value == 1

    review_sheet = workbook["Review Required"]

    assert review_sheet["A2"].value == "-K1"
    assert review_sheet["F2"].value == "Missing model, Low confidence"
