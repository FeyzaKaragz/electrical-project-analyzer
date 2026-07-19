from typing import Protocol

from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity

REQUIRED_MOTOR_DATA = (
    "motor_tag",
    "motor_power_kw",
    "motor_current_a",
    "motor_voltage_v",
)

EXPECTED_MOTOR_DATA_DESCRIPTION = (
    "Motor tag, motor power, motor rated current, and motor voltage"
)


class MotorCircuitLike(Protocol):
    """Minimum motor circuit data required by engineering checks."""

    page_number: int
    circuit_name: str | None
    motor_tag: str | None
    motor_power_kw: float | None
    motor_current_a: float | None
    motor_voltage_v: float | None


def check_required_motor_data(
    circuit: MotorCircuitLike,
) -> CheckResult:
    """Check whether the basic motor data is available."""

    missing_fields: list[str] = []

    if circuit.motor_tag is None or not circuit.motor_tag.strip():
        missing_fields.append("motor_tag")

    if circuit.motor_power_kw is None:
        missing_fields.append("motor_power_kw")

    if circuit.motor_current_a is None:
        missing_fields.append("motor_current_a")

    if circuit.motor_voltage_v is None:
        missing_fields.append("motor_voltage_v")

    if missing_fields:
        missing_text = ", ".join(missing_fields)

        return CheckResult(
            rule_code="MOTOR_DATA_001",
            severity=CheckSeverity.REVIEW,
            message=f"Required motor data is missing: {missing_text}.",
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=missing_text,
            expected_value=EXPECTED_MOTOR_DATA_DESCRIPTION,
            recommendation=(
                "Review the PDF extraction result and complete the missing motor data."
            ),
        )

    return CheckResult(
        rule_code="MOTOR_DATA_001",
        severity=CheckSeverity.PASS,
        message="Required motor data is available.",
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value="Complete",
        expected_value=EXPECTED_MOTOR_DATA_DESCRIPTION,
    )
