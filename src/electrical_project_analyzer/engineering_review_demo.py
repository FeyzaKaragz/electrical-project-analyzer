from dataclasses import dataclass

from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.motor_circuit_checks import (
    review_motor_circuit,
)
from electrical_project_analyzer.review.project_power_checks import (
    review_project_power,
)


@dataclass(slots=True)
class DemoProjectRating:
    project_name: str | None
    total_power_kw: float | None
    rated_current_a: float | None
    rated_voltage_v: float | None


@dataclass(slots=True)
class DemoMotorCircuit:
    page_number: int
    circuit_name: str | None
    motor_tag: str | None
    motor_power_kw: float | None
    motor_current_a: float | None
    motor_voltage_v: float | None
    vfd_power_kw: float | None
    vfd_current_a: float | None


def print_result(result: CheckResult) -> None:
    """Print one engineering check result."""

    print(f"[{result.severity.value}] {result.rule_code}")
    print(f"  Message: {result.message}")

    if result.circuit_name is not None:
        print(f"  Circuit: {result.circuit_name}")

    if result.page_number is not None:
        print(f"  Page: {result.page_number}")

    if result.actual_value is not None:
        print(f"  Actual: {result.actual_value}")

    if result.expected_value is not None:
        print(f"  Expected: {result.expected_value}")

    if result.recommendation is not None:
        print(f"  Recommendation: {result.recommendation}")

    print()


def main() -> None:
    """Run engineering checks with known sample project values."""

    project_rating = DemoProjectRating(
        project_name="ODS & HEX PUMP CONTROL PANEL",
        total_power_kw=12.5,
        rated_current_a=22.0,
        rated_voltage_v=400.0,
    )

    motor_circuits = [
        DemoMotorCircuit(
            page_number=3,
            circuit_name="ODS-1000 Pump",
            motor_tag="-3M1",
            motor_power_kw=4.0,
            motor_current_a=7.23,
            motor_voltage_v=400.0,
            vfd_power_kw=5.5,
            vfd_current_a=13.0,
        ),
        DemoMotorCircuit(
            page_number=4,
            circuit_name="ODS-2000 Pump",
            motor_tag="-4M1",
            motor_power_kw=7.5,
            motor_current_a=13.55,
            motor_voltage_v=400.0,
            vfd_power_kw=7.5,
            vfd_current_a=17.0,
        ),
        DemoMotorCircuit(
            page_number=5,
            circuit_name="Water Cooling Loop Pump",
            motor_tag="-5M1",
            motor_power_kw=0.65,
            motor_current_a=1.18,
            motor_voltage_v=400.0,
            vfd_power_kw=1.5,
            vfd_current_a=3.7,
        ),
    ]

    print("MOTOR CIRCUIT CHECKS")
    print("=" * 60)

    for circuit in motor_circuits:
        for result in review_motor_circuit(circuit):
            print_result(result)

    print("PROJECT POWER CHECKS")
    print("=" * 60)

    for result in review_project_power(
        project_rating,
        motor_circuits,
    ):
        print_result(result)

    print("Calculation notes:")
    print("- Motor current uses assumed cos(phi)=0.85.")
    print("- Motor current uses assumed efficiency=0.90.")
    print("- Project current uses assumed cos(phi)=0.85.")
    print("- Simultaneity, VFD losses, and auxiliary loads are not included.")


if __name__ == "__main__":
    main()
