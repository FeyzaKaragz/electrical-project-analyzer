from dataclasses import dataclass

from electrical_project_analyzer.review.check_severity import CheckSeverity
from electrical_project_analyzer.review.motor_circuit_checks import (
    check_required_motor_data,
)


@dataclass
class MotorCircuitStub:
    page_number: int = 3
    circuit_name: str | None = "ODS-1000 Pump"
    motor_tag: str | None = "-3M1"
    motor_power_kw: float | None = 4.0
    motor_current_a: float | None = 7.23
    motor_voltage_v: float | None = 400.0


def test_required_motor_data_returns_pass_when_data_is_complete() -> None:
    circuit = MotorCircuitStub()

    result = check_required_motor_data(circuit)

    assert result.rule_code == "MOTOR_DATA_001"
    assert result.severity is CheckSeverity.PASS
    assert result.page_number == 3
    assert result.circuit_name == "ODS-1000 Pump"
    assert result.actual_value == "Complete"
    assert result.recommendation is None


def test_required_motor_data_returns_review_for_missing_values() -> None:
    circuit = MotorCircuitStub(
        motor_current_a=None,
        motor_voltage_v=None,
    )

    result = check_required_motor_data(circuit)

    assert result.rule_code == "MOTOR_DATA_001"
    assert result.severity is CheckSeverity.REVIEW
    assert result.actual_value == "motor_current_a, motor_voltage_v"
    assert result.recommendation is not None


def test_required_motor_data_treats_blank_motor_tag_as_missing() -> None:
    circuit = MotorCircuitStub(
        motor_tag="   ",
    )

    result = check_required_motor_data(circuit)

    assert result.severity is CheckSeverity.REVIEW
    assert result.actual_value == "motor_tag"
    assert "motor_tag" in result.message
