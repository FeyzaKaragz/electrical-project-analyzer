from pathlib import Path

from electrical_project_analyzer.application.analysis_result import (
    ProjectAnalysisResult,
)
from electrical_project_analyzer.application.analysis_service import (
    ProgressCallback,
)


class ProjectAnalysisService:
    """Run the complete deterministic PDF analysis pipeline."""

    def analyze(
        self,
        pdf_path: Path,
        progress_callback: ProgressCallback | None = None,
    ) -> ProjectAnalysisResult:
        """Analyze one real electrical project PDF."""

        raise NotImplementedError("Connect the existing PDF analysis pipeline here.")
