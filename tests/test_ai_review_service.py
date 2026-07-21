import pytest

from electrical_project_analyzer.ai.review_input import (
    AiEngineeringReviewInput,
)
from electrical_project_analyzer.ai.review_output import (
    AiEngineeringReview,
    AiFindingNarrative,
)
from electrical_project_analyzer.ai.review_service import (
    AiEngineeringReviewService,
    AiReviewValidationError,
)
from electrical_project_analyzer.findings.finding_report import FindingReport
from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity


class FakeReviewProvider:
    def __init__(
        self,
        review: AiEngineeringReview,
    ) -> None:
        self.review_result = review
        self.received_input: AiEngineeringReviewInput | None = None

    def review(
        self,
        review_input: AiEngineeringReviewInput,
    ) -> AiEngineeringReview:
        self.received_input = review_input
        return self.review_result


def make_review_input() -> AiEngineeringReviewInput:
    results = [
        CheckResult(
            rule_code="VFD_CURRENT_001",
            severity=CheckSeverity.ERROR,
            message="VFD current is insufficient.",
        ),
        CheckResult(
            rule_code="CABLE_DROP_001",
            severity=CheckSeverity.WARNING,
            message="Voltage drop requires attention.",
        ),
        CheckResult(
            rule_code="MOTOR_DATA_001",
            severity=CheckSeverity.REVIEW,
            message="Motor data is missing.",
        ),
        CheckResult(
            rule_code="PASS_RULE",
            severity=CheckSeverity.PASS,
            message="Check passed.",
        ),
    ]

    report = FindingReport.from_check_result_groups(results)

    return AiEngineeringReviewInput.from_finding_report(report)


def make_valid_review(
    review_input: AiEngineeringReviewInput,
) -> AiEngineeringReview:
    narratives = [
        AiFindingNarrative(
            finding_id=finding_id,
            explanation=f"Explanation for {finding_id}.",
            engineering_impact="Engineering impact.",
            next_step="Review the deterministic finding.",
        )
        for finding_id in review_input.actionable_finding_ids
    ]

    return AiEngineeringReview(
        executive_summary="Three findings require attention.",
        priority_order=list(review_input.actionable_finding_ids),
        finding_explanations=narratives,
        overall_recommendations=["Complete the required engineering review."],
        limitations=["The review is based only on supplied findings."],
    )


def test_ai_review_service_returns_valid_review() -> None:
    review_input = make_review_input()
    provider = FakeReviewProvider(make_valid_review(review_input))
    service = AiEngineeringReviewService(provider=provider)

    review = service.create_review(review_input)

    assert review.executive_summary == ("Three findings require attention.")
    assert provider.received_input is review_input


def test_ai_review_service_rejects_missing_explanation() -> None:
    review_input = make_review_input()
    review = make_valid_review(review_input)

    invalid_review = review.model_copy(
        update={"finding_explanations": (review.finding_explanations[:-1])}
    )

    service = AiEngineeringReviewService(provider=FakeReviewProvider(invalid_review))

    with pytest.raises(
        AiReviewValidationError,
        match="finding_explanations",
    ):
        service.create_review(review_input)


def test_ai_review_service_rejects_duplicate_ids() -> None:
    review_input = make_review_input()
    review = make_valid_review(review_input)

    duplicated_explanation = review.finding_explanations[0]

    invalid_review = review.model_copy(
        update={
            "finding_explanations": [
                duplicated_explanation,
                duplicated_explanation,
                *review.finding_explanations[2:],
            ]
        }
    )

    service = AiEngineeringReviewService(provider=FakeReviewProvider(invalid_review))

    with pytest.raises(
        AiReviewValidationError,
        match="duplicate",
    ):
        service.create_review(review_input)


def test_ai_review_service_rejects_invalid_priority_hierarchy() -> None:
    review_input = make_review_input()
    review = make_valid_review(review_input)

    invalid_review = review.model_copy(
        update={"priority_order": list(reversed(review.priority_order))}
    )

    service = AiEngineeringReviewService(provider=FakeReviewProvider(invalid_review))

    with pytest.raises(
        AiReviewValidationError,
        match="hierarchy",
    ):
        service.create_review(review_input)
