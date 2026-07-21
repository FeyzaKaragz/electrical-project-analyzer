from pathlib import Path

import pytest

from electrical_project_analyzer.application.existing_pdf_pipeline import (
    ExistingPdfPipeline,
)


def test_existing_pipeline_extracts_project_rating() -> None:
    project_root = Path(__file__).resolve().parents[1]

    pdf_path = project_root / "data" / "sample_pdfs" / "test_drawing.pdf"

    if not pdf_path.exists():
        pytest.skip("Sample project PDF is unavailable.")

    pipeline = ExistingPdfPipeline()

    rating = pipeline._extract_project_rating(pdf_path)

    assert rating.project_name is not None
    assert rating.project_id is not None
    assert rating.total_power_kw is not None
    assert rating.rated_current_a is not None
    assert rating.rated_voltage_v is not None
