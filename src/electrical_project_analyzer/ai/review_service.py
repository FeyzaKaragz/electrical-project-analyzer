from dataclasses import dataclass

from electrical_project_analyzer.ai.review_input import (
    AiEngineeringReviewInput,
)
from electrical_project_analyzer.ai.review_output import (
    AiEngineeringReview,
)
from electrical_project_analyzer.ai.reviewer import AiReviewProvider

SEVERITY_PRIORITY = {
    "ERROR": 0,
    "WARNING": 1,
    "REVIEW": 2,
    "PASS": 3,
}


class AiReviewValidationError(ValueError):
    """Raised when AI output violates deterministic review rules."""


def _validate_exact_ids(
    label: str,
    actual_ids: tuple[str, ...],
    expected_ids: tuple[str, ...],
) -> None:
    if len(actual_ids) != len(set(actual_ids)):
        raise AiReviewValidationError(f"{label} contains duplicate finding IDs.")

    actual_set = set(actual_ids)
    expected_set = set(expected_ids)

    if actual_set != expected_set:
        missing_ids = sorted(expected_set - actual_set)
        unexpected_ids = sorted(actual_set - expected_set)

        raise AiReviewValidationError(
            f"{label} does not match actionable findings. "
            f"Missing: {missing_ids}. "
            f"Unexpected: {unexpected_ids}."
        )


def validate_ai_review(
    review_input: AiEngineeringReviewInput,
    review: AiEngineeringReview,
) -> None:
    """Validate AI output against deterministic findings."""

    expected_ids = review_input.actionable_finding_ids

    explanation_ids = tuple(
        explanation.finding_id for explanation in review.finding_explanations
    )

    priority_ids = tuple(review.priority_order)

    _validate_exact_ids(
        label="finding_explanations",
        actual_ids=explanation_ids,
        expected_ids=expected_ids,
    )

    _validate_exact_ids(
        label="priority_order",
        actual_ids=priority_ids,
        expected_ids=expected_ids,
    )

    severity_lookup = review_input.severity_by_finding_id

    priority_ranks = [
        SEVERITY_PRIORITY[severity_lookup[finding_id]] for finding_id in priority_ids
    ]

    if priority_ranks != sorted(priority_ranks):
        raise AiReviewValidationError(
            "priority_order violates the ERROR, WARNING, REVIEW hierarchy."
        )


@dataclass(slots=True)
class AiEngineeringReviewService:
    """Run an AI reviewer and validate its structured output."""

    provider: AiReviewProvider

    def create_review(
        self,
        review_input: AiEngineeringReviewInput,
    ) -> AiEngineeringReview:
        """Create and validate an AI engineering review."""

        review = self.provider.review(review_input)

        validate_ai_review(
            review_input=review_input,
            review=review,
        )

        return review
