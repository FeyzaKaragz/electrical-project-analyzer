from pathlib import Path

from electrical_project_analyzer.application.analysis_result import (
    ProjectAnalysisResult,
    ProjectSummaryData,
)
from electrical_project_analyzer.findings.finding_report import FindingReport


def test_project_summary_returns_display_rows() -> None:
    summary = ProjectSummaryData(
        project_name="Test Panel",
        project_id="TEST-001",
        total_power_kw=12.5,
        rated_current_a=22.0,
        rated_voltage_v=400.0,
    )

    rows = dict(summary.display_rows())

    assert rows["Project Name"] == "Test Panel"
    assert rows["Project ID"] == "TEST-001"
    assert rows["Total Power"] == "12.5 kW"
    assert rows["Rated Current"] == "22 A"
    assert rows["Rated Voltage"] == "400 V"
    assert rows["Control Voltage"] == "-"


def test_project_analysis_result_stores_empty_collections() -> None:
    report = FindingReport.from_check_result_groups([])

    result = ProjectAnalysisResult(
        pdf_path=Path("test.pdf"),
        project_summary=ProjectSummaryData(),
        bom_rows=(),
        motor_circuits=(),
        finding_report=report,
    )

    assert result.pdf_path == Path("test.pdf")
    assert result.bom_rows == ()
    assert result.motor_circuits == ()
    assert result.finding_report.summary.total_count == 0
