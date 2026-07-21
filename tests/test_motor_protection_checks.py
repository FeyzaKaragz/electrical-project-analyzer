from dataclasses import dataclass

from electrical_project_analyzer.review.check_severity import CheckSeverity
from electrical_project_analyzer.review.motor_protection_checks import (
    check_vfd_motor_overload_protection,
    review_motor_protection,
)
from electrical_project_analyzer.review.protection_check_context import (
    ProtectionCheckContext,
)


@dataclass
class MotorProtectionCircuitStub:
    page_number: int = 3
    circuit_name: str | None = "ODS-1000 Pump"
    motor_current_a: float | None = 7.23


def test_motor_overload_protection_returns_pass() -> None:
    context = ProtectionCheckContext(
        vfd_motor_overload_protection_enabled=True,
    )

    result = check_vfd_motor_overload_protection(
        MotorProtectionCircuitStub(),
        context,
    )

    assert result.rule_code == "MOTOR_OVERLOAD_001"
    assert result.severity is CheckSeverity.PASS
    assert result.actual_value == "Enabled"
    assert "7.23 A" in str(result.expected_value)


def test_motor_overload_protection_returns_error() -> None:
    context = ProtectionCheckContext(
        vfd_motor_overload_protection_enabled=False,
    )

    result = check_vfd_motor_overload_protection(
        MotorProtectionCircuitStub(),
        context,
    )

    assert result.severity is CheckSeverity.ERROR
    assert result.actual_value == "Disabled"


def test_motor_overload_protection_returns_review() -> None:
    result = check_vfd_motor_overload_protection(
        MotorProtectionCircuitStub(),
        ProtectionCheckContext(),
    )

    assert result.severity is CheckSeverity.REVIEW


def test_motor_overload_pass_reports_missing_motor_current() -> None:
    context = ProtectionCheckContext(
        vfd_motor_overload_protection_enabled=True,
    )
    circuit = MotorProtectionCircuitStub(
        motor_current_a=None,
    )

    result = check_vfd_motor_overload_protection(
        circuit,
        context,
    )

    assert result.severity is CheckSeverity.PASS
    assert result.expected_value == "Motor rated current is missing"


def test_review_motor_protection_runs_all_checks() -> None:
    context = ProtectionCheckContext(
        vfd_motor_overload_protection_enabled=True,
    )

    results = review_motor_protection(
        MotorProtectionCircuitStub(),
        context,
    )

    assert [result.rule_code for result in results] == [
        "MOTOR_OVERLOAD_001",
    ]
