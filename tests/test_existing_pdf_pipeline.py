from pathlib import Path

import pytest

from electrical_project_analyzer.application.existing_pdf_pipeline import (
    ExistingPdfPipeline,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

SAMPLE_PDF_PATH = PROJECT_ROOT / "data" / "sample_pdfs" / "test_drawing.pdf"

CATALOG_DB_PATH = PROJECT_ROOT / "data" / "catalog" / "equipment_catalog.db"


def require_sample_pdf() -> None:
    if not SAMPLE_PDF_PATH.exists():
        pytest.skip("Sample project PDF is unavailable.")


def require_catalog_database() -> None:
    if not CATALOG_DB_PATH.exists():
        pytest.skip("Equipment catalog database is unavailable.")


def test_existing_pipeline_extracts_project_rating() -> None:
    require_sample_pdf()

    pipeline = ExistingPdfPipeline(catalog_db_path=CATALOG_DB_PATH)

    rating = pipeline._extract_project_rating(SAMPLE_PDF_PATH)

    assert rating.project_name is not None
    assert rating.project_id is not None
    assert rating.total_power_kw is not None
    assert rating.rated_current_a is not None
    assert rating.rated_voltage_v is not None


def test_existing_pipeline_extracts_bom() -> None:
    require_sample_pdf()
    require_catalog_database()

    pipeline = ExistingPdfPipeline(catalog_db_path=CATALOG_DB_PATH)

    bom_items = pipeline._extract_bom(SAMPLE_PDF_PATH)

    assert isinstance(
        bom_items,
        tuple,
    )
    assert len(bom_items) > 0
    assert all(item is not None for item in bom_items)


def test_existing_pipeline_rejects_missing_catalog(
    tmp_path: Path,
) -> None:
    require_sample_pdf()

    missing_catalog_path = tmp_path / "missing_catalog.db"

    pipeline = ExistingPdfPipeline(catalog_db_path=missing_catalog_path)

    with pytest.raises(
        FileNotFoundError,
        match="catalog database",
    ):
        pipeline._extract_bom(SAMPLE_PDF_PATH)
