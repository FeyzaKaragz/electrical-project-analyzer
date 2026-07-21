from typing import Protocol

from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity
from electrical_project_analyzer.review.protection_check_context import (
    ProtectionCheckContext,
)


class MotorProtectionCircuitLike(Protocol):
    """Circuit information required by motor protection checks."""

    page_number: int
    circuit_name: str | None
    motor_current_a: float | None


def check_vfd_motor_overload_protection(
    circuit: MotorProtectionCircuitLike,
    context: ProtectionCheckContext,
) -> CheckResult:
    """Check whether VFD electronic motor overload protection is enabled."""

    enabled = context.vfd_motor_overload_protection_enabled

    if enabled is None:
        return CheckResult(
            rule_code="MOTOR_OVERLOAD_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "The status of the VFD electronic motor overload protection is unknown."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=None,
            expected_value="Enabled and configured motor overload protection",
            recommendation=(
                "Verify that the VFD motor protection function is active "
                "and configured using the motor nameplate data."
            ),
        )

    if enabled is False:
        return CheckResult(
            rule_code="MOTOR_OVERLOAD_001",
            severity=CheckSeverity.ERROR,
            message="The VFD electronic motor overload protection is disabled.",
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value="Disabled",
            expected_value="Enabled",
            recommendation=(
                "Enable and configure the VFD motor overload protection "
                "or provide a suitable separate motor protection device."
            ),
        )

    motor_current_text: str

    if circuit.motor_current_a is None:
        motor_current_text = "Motor rated current is missing"
    else:
        motor_current_text = f"Verify setting against {circuit.motor_current_a:.2f} A"

    return CheckResult(
        rule_code="MOTOR_OVERLOAD_001",
        severity=CheckSeverity.PASS,
        message="The VFD electronic motor overload protection is enabled.",
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value="Enabled",
        expected_value=motor_current_text,
        recommendation=(
            "Confirm the motor current, thermal model, overload class, "
            "cooling conditions, and reset behavior in the VFD parameters."
        ),
    )


def review_motor_protection(
    circuit: MotorProtectionCircuitLike,
    context: ProtectionCheckContext,
) -> list[CheckResult]:
    """Run motor protection checks."""

    return [
        check_vfd_motor_overload_protection(
            circuit,
            context,
        )
    ]
