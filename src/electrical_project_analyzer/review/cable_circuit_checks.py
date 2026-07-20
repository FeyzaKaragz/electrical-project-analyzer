from collections.abc import Iterable
from typing import Protocol

from electrical_project_analyzer.calculations.cable_ampacity import (
    AmpacityCalculation,
    CableAmpacityTable,
    calculate_adjusted_ampacity,
    find_matching_ampacity_table,
)
from electrical_project_analyzer.calculations.motor_current import (
    calculate_three_phase_motor_current,
)
from electrical_project_analyzer.calculations.voltage_drop import (
    calculate_three_phase_resistive_voltage_drop,
)
from electrical_project_analyzer.review.cable_check_context import (
    CableCheckContext,
)
from electrical_project_analyzer.review.check_result import (
    CheckResult,
)
from electrical_project_analyzer.review.check_severity import (
    CheckSeverity,
)

DEFAULT_VOLTAGE_DROP_LIMIT_PERCENT = 3.0


class CableCircuitLike(Protocol):
    """Motor-circuit fields required by cable checks."""

    page_number: int
    circuit_name: str | None
    motor_power_kw: float | None
    motor_current_a: float | None
    motor_voltage_v: float | None
    motor_cable_section_mm2: float | None
    motor_cable_type: str | None
    mcb_current_a: float | None


def _get_design_current(
    circuit: CableCircuitLike,
) -> tuple[float | None, str]:
    if circuit.motor_current_a is not None and circuit.motor_current_a > 0:
        return (
            circuit.motor_current_a,
            "motor rated current",
        )

    if (
        circuit.motor_power_kw is not None
        and circuit.motor_power_kw > 0
        and circuit.motor_voltage_v is not None
        and circuit.motor_voltage_v > 0
    ):
        calculated_current_a = calculate_three_phase_motor_current(
            power_kw=circuit.motor_power_kw,
            voltage_v=circuit.motor_voltage_v,
        )

        return (
            calculated_current_a,
            "calculated current with assumptions",
        )

    return None, "unavailable"


def _resolve_ampacity(
    circuit: CableCircuitLike,
    context: CableCheckContext,
    tables: Iterable[CableAmpacityTable],
) -> tuple[AmpacityCalculation | None, str | None]:
    section_mm2 = circuit.motor_cable_section_mm2

    if section_mm2 is None:
        return (
            None,
            "motor_cable_section_mm2 is missing",
        )

    if section_mm2 <= 0:
        return (
            None,
            "motor_cable_section_mm2 is not positive",
        )

    missing_context = context.missing_ampacity_fields()

    if missing_context:
        return (
            None,
            "missing context: " + ", ".join(missing_context),
        )

    assert context.installation_method is not None
    assert context.conductor_material is not None
    assert context.insulation_material is not None
    assert context.ambient_temperature_c is not None
    assert context.grouping_factor is not None
    assert context.loaded_conductors is not None

    table = find_matching_ampacity_table(
        tables=tables,
        installation_method=(context.installation_method),
        conductor_material=(context.conductor_material),
        insulation_material=(context.insulation_material),
        loaded_conductors=(context.loaded_conductors),
    )

    if table is None:
        return (
            None,
            "no matching cable ampacity table",
        )

    try:
        calculation = calculate_adjusted_ampacity(
            table=table,
            section_mm2=section_mm2,
            ambient_temperature_c=(context.ambient_temperature_c),
            grouping_factor=(context.grouping_factor),
        )
    except ValueError as error:
        return None, str(error)

    return calculation, None


def _unverified_table_result(
    circuit: CableCircuitLike,
    calculation: AmpacityCalculation,
    rule_code: str,
    checked_value: str,
) -> CheckResult:
    return CheckResult(
        rule_code=rule_code,
        severity=CheckSeverity.REVIEW,
        message=(
            "Cable ampacity was calculated, but the "
            "selected table is not approved for "
            "engineering design."
        ),
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=checked_value,
        expected_value=(f"Adjusted ampacity: {calculation.adjusted_ampacity_a:.2f} A"),
        recommendation=(
            f"Verify table {calculation.table_id} "
            "against an approved and traceable source "
            "before accepting the result."
        ),
    )


def check_motor_current_against_cable_ampacity(
    circuit: CableCircuitLike,
    context: CableCheckContext,
    tables: Iterable[CableAmpacityTable],
) -> CheckResult:
    """Check motor design current against cable ampacity."""

    design_current_a, current_source = _get_design_current(circuit)

    if design_current_a is None:
        return CheckResult(
            rule_code="CABLE_MOTOR_CURRENT_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "Cable ampacity cannot be checked "
                "because motor design current is "
                "unavailable."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=None,
            expected_value=("Motor rated current or calculable motor data"),
            recommendation=("Complete motor current, power, and voltage information."),
        )

    calculation, reason = _resolve_ampacity(
        circuit,
        context,
        tables,
    )

    if calculation is None:
        return CheckResult(
            rule_code="CABLE_MOTOR_CURRENT_001",
            severity=CheckSeverity.REVIEW,
            message=("Cable ampacity cannot be determined."),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=(f"{design_current_a:.2f} A ({current_source})"),
            expected_value=reason,
            recommendation=(
                "Complete cable installation data or "
                "add the required approved ampacity "
                "table."
            ),
        )

    checked_value = f"{design_current_a:.2f} A ({current_source})"

    if calculation.verification_status.casefold() != "verified":
        return _unverified_table_result(
            circuit=circuit,
            calculation=calculation,
            rule_code="CABLE_MOTOR_CURRENT_001",
            checked_value=checked_value,
        )

    if design_current_a > calculation.adjusted_ampacity_a:
        return CheckResult(
            rule_code="CABLE_MOTOR_CURRENT_001",
            severity=CheckSeverity.ERROR,
            message=("Motor design current exceeds adjusted cable ampacity."),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=checked_value,
            expected_value=(f"<= {calculation.adjusted_ampacity_a:.2f} A"),
            recommendation=(
                "Increase cable section or review "
                "installation and correction factors "
                "using the approved design table."
            ),
        )

    return CheckResult(
        rule_code="CABLE_MOTOR_CURRENT_001",
        severity=CheckSeverity.PASS,
        message=("Motor design current does not exceed cable ampacity."),
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=checked_value,
        expected_value=(f"<= {calculation.adjusted_ampacity_a:.2f} A"),
    )


def check_mcb_against_cable_ampacity(
    circuit: CableCircuitLike,
    context: CableCheckContext,
    tables: Iterable[CableAmpacityTable],
) -> CheckResult:
    """Check MCB nominal current against cable ampacity."""

    if circuit.mcb_current_a is None or circuit.mcb_current_a <= 0:
        return CheckResult(
            rule_code="CABLE_MCB_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "MCB-to-cable coordination cannot be "
                "checked because MCB current is missing "
                "or invalid."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=circuit.mcb_current_a,
            expected_value=("Positive MCB nominal current"),
            recommendation=("Review the extracted MCB data."),
        )

    calculation, reason = _resolve_ampacity(
        circuit,
        context,
        tables,
    )

    if calculation is None:
        return CheckResult(
            rule_code="CABLE_MCB_001",
            severity=CheckSeverity.REVIEW,
            message=("MCB-to-cable coordination cannot be determined."),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=(f"{circuit.mcb_current_a:.2f} A"),
            expected_value=reason,
            recommendation=(
                "Complete cable installation data or "
                "add the required approved ampacity "
                "table."
            ),
        )

    checked_value = f"{circuit.mcb_current_a:.2f} A"

    if calculation.verification_status.casefold() != "verified":
        return _unverified_table_result(
            circuit=circuit,
            calculation=calculation,
            rule_code="CABLE_MCB_001",
            checked_value=checked_value,
        )

    if circuit.mcb_current_a > calculation.adjusted_ampacity_a:
        return CheckResult(
            rule_code="CABLE_MCB_001",
            severity=CheckSeverity.ERROR,
            message=("MCB nominal current exceeds adjusted cable ampacity."),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=checked_value,
            expected_value=(f"<= {calculation.adjusted_ampacity_a:.2f} A"),
            recommendation=(
                "Reduce the protective-device rating "
                "or increase cable section after a "
                "complete coordination review."
            ),
        )

    return CheckResult(
        rule_code="CABLE_MCB_001",
        severity=CheckSeverity.PASS,
        message=("MCB nominal current does not exceed cable ampacity."),
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=checked_value,
        expected_value=(f"<= {calculation.adjusted_ampacity_a:.2f} A"),
    )


def check_cable_type_data(
    circuit: CableCircuitLike,
) -> CheckResult:
    """Check whether cable type information is available."""

    cable_type = circuit.motor_cable_type

    if cable_type is None or not cable_type.strip():
        return CheckResult(
            rule_code="CABLE_TYPE_DATA_001",
            severity=CheckSeverity.REVIEW,
            message="Motor cable type is missing.",
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=None,
            expected_value="Motor cable type",
            recommendation=(
                "Extract or enter the cable type before "
                "checking EMC, voltage rating, "
                "insulation, and application suitability."
            ),
        )

    return CheckResult(
        rule_code="CABLE_TYPE_DATA_001",
        severity=CheckSeverity.PASS,
        message=("Motor cable type data is available."),
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=cable_type.strip(),
        expected_value="Non-empty cable type",
        recommendation=("Cable-type suitability is not yet evaluated by this rule."),
    )


def check_cable_voltage_drop(
    circuit: CableCircuitLike,
    context: CableCheckContext,
    limit_percent: float = (DEFAULT_VOLTAGE_DROP_LIMIT_PERCENT),
) -> CheckResult:
    """Check approximate resistive voltage drop."""

    if limit_percent <= 0:
        raise ValueError("Voltage-drop limit must be greater than zero.")

    if context.cable_length_m is None:
        return CheckResult(
            rule_code="CABLE_VOLTAGE_DROP_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "Voltage drop cannot be calculated because cable length is missing."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=None,
            expected_value="Cable length in metres",
            recommendation=("Extract or enter the one-way cable length."),
        )

    design_current_a, current_source = _get_design_current(circuit)

    if (
        design_current_a is None
        or circuit.motor_voltage_v is None
        or circuit.motor_voltage_v <= 0
        or circuit.motor_cable_section_mm2 is None
        or circuit.motor_cable_section_mm2 <= 0
        or context.conductor_material is None
    ):
        return CheckResult(
            rule_code="CABLE_VOLTAGE_DROP_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "Voltage drop cannot be calculated "
                "because required data is missing "
                "or invalid."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=None,
            expected_value=(
                "Current, voltage, cable section, length, and conductor material"
            ),
            recommendation=("Complete the required cable and motor data."),
        )

    try:
        calculation = calculate_three_phase_resistive_voltage_drop(
            current_a=design_current_a,
            voltage_v=circuit.motor_voltage_v,
            cable_length_m=context.cable_length_m,
            cable_section_mm2=(circuit.motor_cable_section_mm2),
            conductor_material=(context.conductor_material),
        )
    except ValueError as error:
        return CheckResult(
            rule_code="CABLE_VOLTAGE_DROP_001",
            severity=CheckSeverity.REVIEW,
            message=("Voltage drop could not be calculated."),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=str(error),
            expected_value=("Supported and valid cable data"),
            recommendation=("Review the voltage-drop input data."),
        )

    actual_text = (
        f"{calculation.voltage_drop_percent:.2f}% "
        f"({calculation.voltage_drop_v:.2f} V, "
        f"{current_source})"
    )

    if calculation.voltage_drop_percent > limit_percent:
        return CheckResult(
            rule_code="CABLE_VOLTAGE_DROP_001",
            severity=CheckSeverity.WARNING,
            message=(
                "Approximate resistive voltage drop exceeds the configured limit."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=actual_text,
            expected_value=(f"<= {limit_percent:.2f}%"),
            recommendation=(
                "Review cable section and length with "
                "a detailed AC or VFD cable calculation "
                "including temperature and reactance."
            ),
        )

    return CheckResult(
        rule_code="CABLE_VOLTAGE_DROP_001",
        severity=CheckSeverity.PASS,
        message=("Approximate resistive voltage drop is within the configured limit."),
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=actual_text,
        expected_value=(f"<= {limit_percent:.2f}%"),
        recommendation=(
            "This first-pass result ignores conductor "
            "operating temperature, reactance, and "
            "VFD output effects."
        ),
    )


def review_cable_circuit(
    circuit: CableCircuitLike,
    context: CableCheckContext,
    tables: Iterable[CableAmpacityTable],
) -> list[CheckResult]:
    """Run all Session 17 cable checks."""

    table_list = list(tables)

    return [
        check_motor_current_against_cable_ampacity(
            circuit,
            context,
            table_list,
        ),
        check_mcb_against_cable_ampacity(
            circuit,
            context,
            table_list,
        ),
        check_cable_type_data(circuit),
        check_cable_voltage_drop(
            circuit,
            context,
        ),
    ]
