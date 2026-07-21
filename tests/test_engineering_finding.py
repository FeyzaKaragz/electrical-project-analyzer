from electrical_project_analyzer.findings.engineering_finding import (
    EngineeringFinding,
)
from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity


def test_engineering_finding_preserves_check_result_values() -> None:
    result = CheckResult(
        rule_code="VFD_CURRENT_001",
        severity=CheckSeverity.ERROR,
        message="VFD current is lower than motor current.",
        page_number=4,
        circuit_name="ODS-2000 Pump",
        actual_value="10.00 A",
        expected_value=">= 13.55 A",
        recommendation="Review the VFD selection.",
    )

    finding = EngineeringFinding.from_check_result(result)

    assert finding.rule_code == "VFD_CURRENT_001"
    assert finding.severity is CheckSeverity.ERROR
    assert finding.message == result.message
    assert finding.page_number == 4
    assert finding.circuit_name == "ODS-2000 Pump"
    assert finding.actual_value == "10.00 A"
    assert finding.expected_value == ">= 13.55 A"
    assert finding.recommendation == "Review the VFD selection."


def test_error_finding_is_actionable() -> None:
    finding = EngineeringFinding(
        rule_code="TEST_001",
        severity=CheckSeverity.ERROR,
        message="Test error.",
    )

    assert finding.is_actionable is True


def test_pass_finding_is_not_actionable() -> None:
    finding = EngineeringFinding(
        rule_code="TEST_001",
        severity=CheckSeverity.PASS,
        message="Test passed.",
    )

    assert finding.is_actionable is False
