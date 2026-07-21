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


def create_pipeline() -> ExistingPdfPipeline:
    return ExistingPdfPipeline(catalog_db_path=CATALOG_DB_PATH)


def test_existing_pipeline_extracts_project_rating() -> None:
    require_sample_pdf()

    pipeline = create_pipeline()

    rating = pipeline._extract_project_rating(SAMPLE_PDF_PATH)

    assert rating.project_name is not None
    assert rating.project_id is not None
    assert rating.total_power_kw is not None
    assert rating.rated_current_a is not None
    assert rating.rated_voltage_v is not None


def test_existing_pipeline_extracts_bom() -> None:
    require_sample_pdf()
    require_catalog_database()

    pipeline = create_pipeline()

    bom_items = pipeline._extract_bom(SAMPLE_PDF_PATH)

    assert isinstance(
        bom_items,
        tuple,
    )
    assert len(bom_items) > 0
    assert all(item is not None for item in bom_items)


def test_existing_pipeline_extracts_motor_circuits() -> None:
    require_sample_pdf()

    pipeline = create_pipeline()

    circuits = pipeline._extract_motor_circuits(SAMPLE_PDF_PATH)

    assert isinstance(
        circuits,
        tuple,
    )
    assert len(circuits) > 0

    first_circuit = circuits[0]

    assert first_circuit.page_number > 0
    assert first_circuit.circuit_name is not None
    assert first_circuit.motor_tag is not None
    assert first_circuit.motor_power_kw is not None


def test_existing_pipeline_runs_complete_extraction() -> None:
    require_sample_pdf()
    require_catalog_database()

    pipeline = create_pipeline()

    result = pipeline.analyze(SAMPLE_PDF_PATH)

    assert result.project_rating is not None
    assert len(result.bom_items) > 0
    assert len(result.motor_circuits) > 0


def test_existing_pipeline_reports_progress() -> None:
    require_sample_pdf()
    require_catalog_database()

    progress_updates: list[tuple[int, str]] = []

    pipeline = create_pipeline()

    pipeline.analyze(
        SAMPLE_PDF_PATH,
        progress_callback=lambda percentage, message: progress_updates.append(
            (
                percentage,
                message,
            )
        ),
    )

    assert [percentage for percentage, message in progress_updates] == [
        5,
        25,
        50,
        70,
    ]


def test_existing_pipeline_rejects_missing_pdf(
    tmp_path: Path,
) -> None:
    pipeline = create_pipeline()

    missing_pdf_path = tmp_path / "missing.pdf"

    with pytest.raises(
        FileNotFoundError,
        match="PDF file does not exist",
    ):
        pipeline.analyze(missing_pdf_path)


def test_existing_pipeline_rejects_non_pdf_file(
    tmp_path: Path,
) -> None:
    text_path = tmp_path / "project.txt"
    text_path.write_text(
        "test",
        encoding="utf-8",
    )

    pipeline = create_pipeline()

    with pytest.raises(
        ValueError,
        match=r"\.pdf extension",
    ):
        pipeline.analyze(text_path)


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
