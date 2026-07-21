from pathlib import Path

from electrical_project_analyzer.application.analysis_service import (
    ProgressCallback,
)
from electrical_project_analyzer.application.raw_analysis_result import (
    RawProjectAnalysisResult,
)
from electrical_project_analyzer.drawing.pdf_reader import (
    PdfReader,
)
from electrical_project_analyzer.drawing.project_rating_parser import (
    parse_project_rating,
)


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
        """Extract BOM items from the PDF."""

        raise NotImplementedError("BOM extraction will be connected in the next step.")

    def _extract_motor_circuits(
        self,
        pdf_path: Path,
    ) -> tuple[object, ...]:
        """Extract motor circuits from the PDF."""

        raise NotImplementedError("Motor circuit extraction will be connected later.")
