from electrical_project_analyzer.application.analysis_service import (
    DemoProjectAnalysisService,
)


def test_demo_analysis_service_returns_result(
    tmp_path,
) -> None:
    pdf_path = tmp_path / "test.pdf"
    pdf_path.write_bytes(b"%PDF-1.4")

    service = DemoProjectAnalysisService()

    result = service.analyze(pdf_path)

    assert result.pdf_path == pdf_path
    assert result.project_summary.total_power_kw == 12.5
    assert len(result.bom_rows) == 3
    assert len(result.motor_circuits) == 2
    assert result.finding_report.summary.error_count == 1


def test_demo_analysis_service_reports_progress(
    tmp_path,
) -> None:
    pdf_path = tmp_path / "test.pdf"
    pdf_path.write_bytes(b"%PDF-1.4")

    progress_values: list[int] = []

    service = DemoProjectAnalysisService()

    service.analyze(
        pdf_path,
        progress_callback=lambda percentage, message: progress_values.append(
            percentage
        ),
    )

    assert progress_values == [
        10,
        35,
        60,
        80,
        100,
    ]


def test_demo_analysis_service_rejects_missing_file(
    tmp_path,
) -> None:
    service = DemoProjectAnalysisService()

    missing_path = tmp_path / "missing.pdf"

    try:
        service.analyze(missing_path)
    except FileNotFoundError as error:
        assert "does not exist" in str(error)
    else:
        raise AssertionError("Expected FileNotFoundError.")
