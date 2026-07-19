from dataclasses import dataclass

from electrical_project_analyzer.review.check_severity import CheckSeverity
from electrical_project_analyzer.review.motor_circuit_checks import (
    check_motor_current_consistency,
    check_required_motor_data,
    check_vfd_current,
    check_vfd_power,
    review_motor_circuit,
)


@dataclass
class MotorCircuitStub:
    page_number: int = 3
    circuit_name: str | None = "ODS-1000 Pump"
    motor_tag: str | None = "-3M1"
    motor_power_kw: float | None = 4.0
    motor_current_a: float | None = 7.23
    motor_voltage_v: float | None = 400.0
    vfd_power_kw: float | None = 5.5
    vfd_current_a: float | None = 13.0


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


def test_motor_current_consistency_returns_pass() -> None:
    circuit = MotorCircuitStub(
        motor_power_kw=4.0,
        motor_current_a=7.23,
        motor_voltage_v=400.0,
    )

    result = check_motor_current_consistency(circuit)

    assert result.rule_code == "MOTOR_CURRENT_001"
    assert result.severity is CheckSeverity.PASS
    assert result.actual_value == "7.23 A"
    assert result.recommendation is None


def test_motor_current_consistency_returns_warning() -> None:
    circuit = MotorCircuitStub(
        motor_power_kw=4.0,
        motor_current_a=9.0,
        motor_voltage_v=400.0,
    )

    result = check_motor_current_consistency(circuit)

    assert result.severity is CheckSeverity.WARNING
    assert result.recommendation is not None


def test_motor_current_consistency_returns_error() -> None:
    circuit = MotorCircuitStub(
        motor_power_kw=4.0,
        motor_current_a=11.0,
        motor_voltage_v=400.0,
    )

    result = check_motor_current_consistency(circuit)

    assert result.severity is CheckSeverity.ERROR
    assert result.recommendation is not None


def test_motor_current_consistency_returns_review_when_missing() -> None:
    circuit = MotorCircuitStub(
        motor_current_a=None,
    )

    result = check_motor_current_consistency(circuit)

    assert result.severity is CheckSeverity.REVIEW


def test_vfd_power_returns_pass_for_larger_vfd() -> None:
    circuit = MotorCircuitStub(
        motor_power_kw=4.0,
        vfd_power_kw=5.5,
    )

    result = check_vfd_power(circuit)

    assert result.rule_code == "VFD_POWER_001"
    assert result.severity is CheckSeverity.PASS


def test_vfd_power_returns_pass_for_equal_power() -> None:
    circuit = MotorCircuitStub(
        motor_power_kw=7.5,
        vfd_power_kw=7.5,
    )

    result = check_vfd_power(circuit)

    assert result.severity is CheckSeverity.PASS


def test_vfd_power_returns_error_for_smaller_vfd() -> None:
    circuit = MotorCircuitStub(
        motor_power_kw=7.5,
        vfd_power_kw=5.5,
    )

    result = check_vfd_power(circuit)

    assert result.severity is CheckSeverity.ERROR


def test_vfd_power_returns_review_when_data_is_missing() -> None:
    circuit = MotorCircuitStub(
        vfd_power_kw=None,
    )

    result = check_vfd_power(circuit)

    assert result.severity is CheckSeverity.REVIEW


def test_vfd_current_returns_pass_for_larger_current() -> None:
    circuit = MotorCircuitStub(
        motor_current_a=7.23,
        vfd_current_a=13.0,
    )

    result = check_vfd_current(circuit)

    assert result.rule_code == "VFD_CURRENT_001"
    assert result.severity is CheckSeverity.PASS


def test_vfd_current_returns_error_for_smaller_current() -> None:
    circuit = MotorCircuitStub(
        motor_current_a=13.55,
        vfd_current_a=10.0,
    )

    result = check_vfd_current(circuit)

    assert result.severity is CheckSeverity.ERROR


def test_vfd_current_returns_review_when_data_is_missing() -> None:
    circuit = MotorCircuitStub(
        vfd_current_a=None,
    )

    result = check_vfd_current(circuit)

    assert result.severity is CheckSeverity.REVIEW


def test_review_motor_circuit_runs_all_checks() -> None:
    circuit = MotorCircuitStub()

    results = review_motor_circuit(circuit)

    assert [result.rule_code for result in results] == [
        "MOTOR_DATA_001",
        "MOTOR_CURRENT_001",
        "VFD_POWER_001",
        "VFD_CURRENT_001",
    ]
