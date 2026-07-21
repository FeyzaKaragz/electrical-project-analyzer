from typing import Protocol

from electrical_project_analyzer.ai.review_input import (
    AiEngineeringReviewInput,
)
from electrical_project_analyzer.ai.review_output import (
    AiEngineeringReview,
)


class AiReviewProvider(Protocol):
    """Interface implemented by AI engineering review providers."""

    def review(
        self,
        review_input: AiEngineeringReviewInput,
    ) -> AiEngineeringReview:
        """Create an AI narrative from deterministic findings."""
