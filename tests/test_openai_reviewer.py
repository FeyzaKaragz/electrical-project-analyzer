from types import SimpleNamespace
from typing import Any

import pytest

from electrical_project_analyzer.ai.openai_reviewer import (
    OpenAiEngineeringReviewer,
)
from electrical_project_analyzer.ai.review_input import (
    AiEngineeringReviewInput,
)
from electrical_project_analyzer.ai.review_output import (
    AiEngineeringReview,
    AiFindingNarrative,
)
from electrical_project_analyzer.findings.finding_report import FindingReport
from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity


class FakeResponses:
    def __init__(
        self,
        output_parsed: AiEngineeringReview | None,
    ) -> None:
        self.output_parsed = output_parsed
        self.received_arguments: dict[str, Any] = {}

    def parse(
        self,
        **kwargs: Any,
    ) -> SimpleNamespace:
        self.received_arguments = kwargs

        return SimpleNamespace(output_parsed=self.output_parsed)


class FakeClient:
    def __init__(
        self,
        output_parsed: AiEngineeringReview | None,
    ) -> None:
        self.responses = FakeResponses(output_parsed)


def make_review_input() -> AiEngineeringReviewInput:
    result = CheckResult(
        rule_code="RCD_TYPE_001",
        severity=CheckSeverity.ERROR,
        message="RCD type does not match.",
    )

    report = FindingReport.from_check_result_groups([result])

    return AiEngineeringReviewInput.from_finding_report(report)


def make_ai_review() -> AiEngineeringReview:
    return AiEngineeringReview(
        executive_summary="One finding requires attention.",
        priority_order=["F0001"],
        finding_explanations=[
            AiFindingNarrative(
                finding_id="F0001",
                explanation="The configured RCD types differ.",
                engineering_impact="Protection suitability is uncertain.",
                next_step="Review the manufacturer requirement.",
            )
        ],
        overall_recommendations=["Confirm the required RCD type."],
        limitations=["No additional manufacturer data was supplied."],
    )


def test_openai_reviewer_uses_responses_parse() -> None:
    client = FakeClient(make_ai_review())
    reviewer = OpenAiEngineeringReviewer(
        model="test-model",
        client=client,
    )

    review = reviewer.review(make_review_input())

    arguments = client.responses.received_arguments

    assert review.executive_summary == ("One finding requires attention.")
    assert arguments["model"] == "test-model"
    assert arguments["text_format"] is AiEngineeringReview
    assert arguments["input"][0]["role"] == "system"
    assert arguments["input"][1]["role"] == "user"


def test_openai_reviewer_rejects_missing_parsed_output() -> None:
    reviewer = OpenAiEngineeringReviewer(
        model="test-model",
        client=FakeClient(None),
    )

    with pytest.raises(
        RuntimeError,
        match="no parsed engineering review",
    ):
        reviewer.review(make_review_input())
