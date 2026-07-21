from openpyxl import load_workbook

from electrical_project_analyzer.application.analysis_service import (
    DemoProjectAnalysisService,
)
from electrical_project_analyzer.application.excel_analysis_exporter import (
    ExcelAnalysisExporter,
)


def test_excel_analysis_exporter_creates_expected_sheets(
    tmp_path,
) -> None:
    pdf_path = tmp_path / "test.pdf"
    pdf_path.write_bytes(b"%PDF-1.4")

    result = DemoProjectAnalysisService().analyze(pdf_path)

    output_path = tmp_path / "analysis.xlsx"

    exported_path = ExcelAnalysisExporter().export(
        result,
        output_path,
    )

    workbook = load_workbook(exported_path)

    assert workbook.sheetnames == [
        "Summary",
        "BOM",
        "Motor Circuits",
        "Engineering Findings",
    ]

    summary_sheet = workbook["Summary"]
    bom_sheet = workbook["BOM"]

    assert summary_sheet["B1"].value == ("ODS & HEX PUMP CONTROL PANEL")
    assert bom_sheet.max_row == 4
