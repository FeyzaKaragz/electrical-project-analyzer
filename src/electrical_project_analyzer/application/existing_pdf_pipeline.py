from pathlib import Path

from electrical_project_analyzer.application.analysis_service import (
    ProgressCallback,
)
from electrical_project_analyzer.application.raw_analysis_result import (
    RawProjectAnalysisResult,
)
from electrical_project_analyzer.bom.aggregator import create_bom
from electrical_project_analyzer.catalog.sqlite_catalog_repository import (
    SQLiteCatalogRepository,
)
from electrical_project_analyzer.catalog.sqlite_equipment_catalog import (
    SQLiteEquipmentCatalog,
)
from electrical_project_analyzer.drawing.candidate_analysis import (
    analyze_candidates,
)
from electrical_project_analyzer.drawing.candidate_converter import (
    convert_candidates_to_equipment,
)
from electrical_project_analyzer.drawing.candidate_extractor import (
    extract_equipment_candidates,
)
from electrical_project_analyzer.drawing.motor_circuit_extractor import (
    extract_motor_circuits,
)
from electrical_project_analyzer.drawing.pdf_reader import (
    PdfReader,
)
from electrical_project_analyzer.drawing.project_rating_parser import (
    parse_project_rating,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DEFAULT_CATALOG_DB_PATH = PROJECT_ROOT / "data" / "catalog" / "equipment_catalog.db"


def _report_progress(
    callback: ProgressCallback | None,
    percentage: int,
    message: str,
) -> None:
    if callback is not None:
        callback(
            percentage,
            message,
        )


class ExistingPdfPipeline:
    """Use the existing PDF modules to extract raw project data."""

    def __init__(
        self,
        catalog_db_path: Path | None = None,
    ) -> None:
        self._catalog_db_path = (
            catalog_db_path if catalog_db_path is not None else DEFAULT_CATALOG_DB_PATH
        )

    def analyze(
        self,
        pdf_path: Path,
        progress_callback: ProgressCallback | None = None,
    ) -> RawProjectAnalysisResult:
        """Extract project, BOM, and motor-circuit data."""

        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file does not exist: {pdf_path}")

        if pdf_path.suffix.casefold() != ".pdf":
            raise ValueError("The selected file must have a .pdf extension.")

        _report_progress(
            progress_callback,
            5,
            "Opening PDF",
        )

        project_rating = self._extract_project_rating(pdf_path)

        _report_progress(
            progress_callback,
            25,
            "Project rating extracted",
        )

        bom_items = self._extract_bom(pdf_path)

        _report_progress(
            progress_callback,
            50,
            "BOM extracted",
        )

        motor_circuits = self._extract_motor_circuits(pdf_path)

        _report_progress(
            progress_callback,
            70,
            "Motor circuits extracted",
        )

        return RawProjectAnalysisResult(
            project_rating=project_rating,
            bom_items=tuple(bom_items),
            motor_circuits=tuple(motor_circuits),
        )

    def _extract_project_rating(
        self,
        pdf_path: Path,
    ) -> object:
        """Extract project rating information from the PDF."""

        reader = PdfReader(pdf_path)
        texts = reader.extract_words()

        return parse_project_rating(texts)

    def _extract_bom(
        self,
        pdf_path: Path,
    ) -> tuple[object, ...]:
        """Extract and enrich BOM items from the PDF."""

        if not self._catalog_db_path.exists():
            raise FileNotFoundError(
                f"Equipment catalog database does not exist: {self._catalog_db_path}"
            )

        reader = PdfReader(pdf_path)
        texts = reader.extract_words()

        candidates = extract_equipment_candidates(
            texts,
            max_distance=100.0,
        )

        report = analyze_candidates(
            candidates,
            min_confidence=1.0,
        )

        equipment_list = convert_candidates_to_equipment(report.unique_valid_candidates)

        catalog_repository = SQLiteCatalogRepository(self._catalog_db_path)

        catalog = SQLiteEquipmentCatalog(catalog_repository)

        enriched_equipment_list = catalog.enrich_equipment_list(equipment_list)

        bom = create_bom(enriched_equipment_list)

        return tuple(bom)

    def _extract_motor_circuits(
        self,
        pdf_path: Path,
    ) -> tuple[object, ...]:
        """Extract motor circuits from the PDF."""

        reader = PdfReader(pdf_path)
        texts = reader.extract_words()

        circuits = extract_motor_circuits(texts)

        return tuple(circuits)
