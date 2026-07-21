from PySide6.QtCore import (
    QObject,
    Signal,
    Slot,
)

from electrical_project_analyzer.ai.review_input import (
    AiEngineeringReviewInput,
)
from electrical_project_analyzer.ai.review_service import (
    AiEngineeringReviewService,
)


class AiReviewWorker(QObject):
    """Run one AI engineering review outside the UI thread."""

    completed = Signal(object)
    failed = Signal(str)
    finished = Signal()

    def __init__(
        self,
        service: AiEngineeringReviewService,
        review_input: AiEngineeringReviewInput,
    ) -> None:
        super().__init__()

        self._service = service
        self._review_input = review_input

    @Slot()
    def run(self) -> None:
        """Create and validate the AI review."""

        try:
            review = self._service.create_review(self._review_input)
            self.completed.emit(review)
        except Exception as error:
            self.failed.emit(str(error))
        finally:
            self.finished.emit()
