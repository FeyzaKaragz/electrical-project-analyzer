from pathlib import Path

from PySide6.QtCore import (
    QObject,
    Signal,
    Slot,
)

from electrical_project_analyzer.application.analysis_service import (
    ProjectAnalysisServiceProtocol,
)


class AnalysisWorker(QObject):
    """Run one PDF analysis outside the main UI thread."""

    progress_changed = Signal(
        int,
        str,
    )
    completed = Signal(object)
    failed = Signal(str)
    finished = Signal()

    def __init__(
        self,
        service: ProjectAnalysisServiceProtocol,
        pdf_path: Path,
    ) -> None:
        super().__init__()

        self._service = service
        self._pdf_path = pdf_path

    def _report_progress(
        self,
        percentage: int,
        message: str,
    ) -> None:
        self.progress_changed.emit(
            percentage,
            message,
        )

    @Slot()
    def run(self) -> None:
        """Run the configured analysis service."""

        try:
            result = self._service.analyze(
                self._pdf_path,
                progress_callback=self._report_progress,
            )

            self.completed.emit(result)
        except Exception as error:
            self.failed.emit(str(error))
        finally:
            self.finished.emit()
