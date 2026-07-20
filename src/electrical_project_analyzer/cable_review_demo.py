from dataclasses import dataclass
from pathlib import Path

from electrical_project_analyzer.calculations.cable_ampacity import (
    load_cable_ampacity_tables,
)
from electrical_project_analyzer.review.cable_check_context import (
    CableCheckContext,
)
from electrical_project_analyzer.review.cable_circuit_checks import (
    review_cable_circuit,
)
from electrical_project_analyzer.review.check_result import (
    CheckResult,
)
from electrical_project_analyzer.review.protective_conductor_checks import (
    ProtectiveConductorInput,
    check_protective_conductor_section,
)


@dataclass(slots=True)
class DemoCableCircuit:
    page_number: int
    circuit_name: str | None
    motor_power_kw: float | None
    motor_current_a: float | None
    motor_voltage_v: float | None
    motor_cable_section_mm2: float | None
    motor_cable_type: str | None
    mcb_current_a: float | None


def print_result(
    result: CheckResult,
) -> None:
    """Print one cable engineering check result."""

    print(
        f"[{result.severity.value}] "
        f"{result.rule_code}"
    )
    print(
        f"  Message: {result.message}"
    )

    if result.circuit_name is not None:
        print(
            f"  Circuit: {result.circuit_name}"
        )

    if result.page_number is not None:
        print(
            f"  Page: {result.page_number}"
        )

    if result.actual_value is not None:
        print(
            f"  Actual: {result.actual_value}"
        )

    if result.expected_value is not None:
        print(
            f"  Expected: {result.expected_value}"
        )

    if result.recommendation is not None:
        print(
            "  Recommendation: "
            f"{result.recommendation}"
        )

    print()


def main() -> None:
    """Run Session 17 checks with sample values."""

    project_root = (
        Path(__file__).resolve().parents[2]
    )

    table_path = (
        project_root
        / "data"
        / "engineering"
        / "cable_ampacity_table.json"
    )

    tables = load_cable_ampacity_tables(
        table_path
    )

    circuit = DemoCableCircuit(
        page_number=3,
        circuit_name="ODS-1000 Pump",
        motor_power_kw=4.0,
        motor_current_a=7.23,
        motor_voltage_v=400.0,
        motor_cable_section_mm2=4.0,
        motor_cable_type="2XSLCH-JB",
        mcb_current_a=25.0,
    )

    context = CableCheckContext(
        installation_method="cable_tray",
        conductor_material="copper",
        insulation_material="xlpe_90c",
        ambient_temperature_c=30.0,
        grouping_factor=1.0,
        loaded_conductors=3,
        cable_length_m=38.0,
    )

    print("CABLE CIRCUIT CHECKS")
    print("=" * 60)

    for result in review_cable_circuit(
        circuit,
        context,
        tables,
    ):
        print_result(result)

    pe_input = ProtectiveConductorInput(
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        phase_section_mm2=(
            circuit.motor_cable_section_mm2
        ),
        pe_section_mm2=4.0,
        same_material=True,
        same_cable_or_enclosure=True,
    )

    print("PROTECTIVE CONDUCTOR CHECK")
    print("=" * 60)

    print_result(
        check_protective_conductor_section(
            pe_input
        )
    )

    print("Engineering notes:")
    print(
        "- The JSON ampacity table is development "
        "data, not approved data."
    )
    print(
        "- Unverified ampacity tables intentionally "
        "produce REVIEW."
    )
    print(
        "- Voltage drop is a first-pass resistive "
        "calculation."
    )
    print(
        "- Detailed design must include AC and "
        "VFD-specific effects."
    )


if __name__ == "__main__":
    main()