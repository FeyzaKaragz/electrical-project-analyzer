import pytest

from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity


def test_check_result_creation() -> None:
    result = CheckResult(
        rule_code="RULE-001",
        severity=CheckSeverity.WARNING,
        message="This is a warning message",
    )

    assert result.rule_code == "RULE-001"
    assert result.severity == CheckSeverity.WARNING
    assert result.message == "This is a warning message"


def test_check_severity_values() -> None:
    assert CheckSeverity.PASS == "PASS"
    assert CheckSeverity.WARNING == "WARNING"
    assert CheckSeverity.ERROR == "ERROR"
    assert CheckSeverity.REVIEW == "REVIEW"


def test_check_severity_can_be_created_from_string() -> None:
    severity = CheckSeverity("WARNING")

    assert severity is CheckSeverity.WARNING


def test_check_result_stores_required_values() -> None:
    result = CheckResult(
        rule_code="MOTOR_DATA_001",
        severity=CheckSeverity.REVIEW,
        message="Motor current is missing.",
    )

    assert result.rule_code == "MOTOR_DATA_001"
    assert result.severity is CheckSeverity.REVIEW
    assert result.message == "Motor current is missing."


def test_check_result_optional_values_default_to_none() -> None:
    result = CheckResult(
        rule_code="MOTOR_DATA_001",
        severity=CheckSeverity.REVIEW,
        message="Motor current is missing.",
    )

    assert result.page_number is None
    assert result.circuit_name is None
    assert result.actual_value is None
    assert result.expected_value is None
    assert result.recommendation is None


def test_check_result_stores_engineering_context() -> None:
    result = CheckResult(
        rule_code="VFD_POWER_001",
        severity=CheckSeverity.ERROR,
        message="VFD power is lower than motor power.",
        page_number=3,
        circuit_name="ODS-1000 Pump",
        actual_value=5.5,
        expected_value=7.5,
        recommendation="Select a VFD suitable for the motor power.",
    )

    assert result.page_number == 3
    assert result.circuit_name == "ODS-1000 Pump"
    assert result.actual_value == 5.5
    assert result.expected_value == 7.5
    assert result.recommendation is not None


def test_check_result_is_immutable() -> None:
    result = CheckResult(
        rule_code="MOTOR_DATA_001",
        severity=CheckSeverity.PASS,
        message="Required motor data is available.",
    )

    with pytest.raises(AttributeError):
        result.message = "Changed message"
