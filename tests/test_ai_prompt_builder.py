from electrical_project_analyzer.ai.prompt_builder import (
    SYSTEM_INSTRUCTIONS,
    build_user_prompt,
)
from electrical_project_analyzer.ai.review_input import (
    AiEngineeringReviewInput,
)
from electrical_project_analyzer.findings.finding_report import FindingReport
from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity


def make_review_input() -> AiEngineeringReviewInput:
    result = CheckResult(
        rule_code="RCD_TYPE_001",
        severity=CheckSeverity.ERROR,
        message="Installed RCD type does not match.",
        page_number=3,
        circuit_name="ODS-1000 Pump",
        actual_value="A",
        expected_value="B",
    )

    report = FindingReport.from_check_result_groups([result])

    return AiEngineeringReviewInput.from_finding_report(
        report,
        project_name="Test Panel",
    )


def test_system_prompt_prevents_recalculation() -> None:
    assert "Do not recalculate electrical values." in (SYSTEM_INSTRUCTIONS)
    assert "Do not change severity levels." in (SYSTEM_INSTRUCTIONS)
    assert "Do not invent standard names" in (SYSTEM_INSTRUCTIONS)


def test_user_prompt_contains_structured_input() -> None:
    prompt = build_user_prompt(make_review_input())

    assert "STRUCTURED INPUT:" in prompt
    assert '"finding_id": "F0001"' in prompt
    assert '"rule_code": "RCD_TYPE_001"' in prompt
    assert '"severity": "ERROR"' in prompt
    assert '"project_name": "Test Panel"' in prompt
