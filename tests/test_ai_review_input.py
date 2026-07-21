from electrical_project_analyzer.ai.review_input import (
    AiEngineeringReviewInput,
)
from electrical_project_analyzer.findings.finding_report import FindingReport
from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity


def make_report() -> FindingReport:
    results = [
        CheckResult(
            rule_code="VFD_CURRENT_001",
            severity=CheckSeverity.ERROR,
            message="VFD current is insufficient.",
            page_number=3,
            circuit_name="Pump A",
        ),
        CheckResult(
            rule_code="VFD_CURRENT_001",
            severity=CheckSeverity.ERROR,
            message="VFD current is insufficient.",
            page_number=4,
            circuit_name="Pump B",
        ),
        CheckResult(
            rule_code="MOTOR_DATA_001",
            severity=CheckSeverity.PASS,
            message="Motor data is complete.",
            page_number=5,
            circuit_name="Pump C",
        ),
    ]

    return FindingReport.from_check_result_groups(results)


def test_ai_review_input_assigns_unique_finding_ids() -> None:
    review_input = AiEngineeringReviewInput.from_finding_report(make_report())

    finding_ids = [finding.finding_id for finding in review_input.findings]

    assert finding_ids == [
        "F0001",
        "F0002",
        "F0003",
    ]
    assert len(finding_ids) == len(set(finding_ids))


def test_ai_review_input_preserves_duplicate_rule_codes() -> None:
    review_input = AiEngineeringReviewInput.from_finding_report(make_report())

    assert review_input.findings[0].rule_code == "VFD_CURRENT_001"
    assert review_input.findings[1].rule_code == "VFD_CURRENT_001"
    assert review_input.findings[0].finding_id != (review_input.findings[1].finding_id)


def test_ai_review_input_returns_actionable_ids() -> None:
    review_input = AiEngineeringReviewInput.from_finding_report(make_report())

    assert review_input.actionable_finding_ids == (
        "F0001",
        "F0002",
    )


def test_ai_review_input_converts_to_dictionary() -> None:
    review_input = AiEngineeringReviewInput.from_finding_report(
        make_report(),
        project_name="Test Panel",
        project_id="TEST-001",
        total_power_kw=12.5,
        rated_current_a=22.0,
        rated_voltage_v=400.0,
        assumptions=("Motor current calculation uses assumed values.",),
    )

    payload = review_input.to_dict()

    assert payload["project"]["project_name"] == "Test Panel"
    assert payload["project"]["project_id"] == "TEST-001"
    assert payload["finding_summary"]["error_count"] == 2
    assert len(payload["findings"]) == 3
    assert payload["findings"][0]["finding_id"] == "F0001"
