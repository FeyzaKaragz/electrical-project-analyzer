import os
import sys

from PySide6.QtWidgets import QApplication

from electrical_project_analyzer.ai.openai_reviewer import (
    OpenAiEngineeringReviewer,
)
from electrical_project_analyzer.ai.review_service import (
    AiEngineeringReviewService,
)
from electrical_project_analyzer.application.analysis_service import (
    DemoProjectAnalysisService,
)
from electrical_project_analyzer.application.excel_analysis_exporter import (
    ExcelAnalysisExporter,
)
from electrical_project_analyzer.ui.main_window import (
    MainWindow,
)


def _create_ai_service() -> AiEngineeringReviewService | None:
    if not os.getenv("OPENAI_API_KEY"):
        return None

    provider = OpenAiEngineeringReviewer()

    return AiEngineeringReviewService(provider=provider)


def run_app() -> int:
    """Create and run the desktop application."""

    application = QApplication.instance()

    if application is None:
        application = QApplication(sys.argv)

    window = MainWindow(
        analysis_service=DemoProjectAnalysisService(),
        exporter=ExcelAnalysisExporter(),
        ai_service=_create_ai_service(),
    )

    window.show()

    return application.exec()
