from electrical_project_analyzer.application.raw_analysis_result import (
    RawProjectAnalysisResult,
)


def test_raw_analysis_result_stores_extracted_data() -> None:
    result = RawProjectAnalysisResult(
        project_rating="project",
        bom_items=("bom-1", "bom-2"),
        motor_circuits=("motor-1",),
    )

    assert result.project_rating == "project"
    assert result.bom_items == (
        "bom-1",
        "bom-2",
    )
    assert result.motor_circuits == ("motor-1",)
