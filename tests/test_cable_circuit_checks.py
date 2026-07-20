from dataclasses import dataclass

from electrical_project_analyzer.calculations.cable_ampacity import (
    CableAmpacityTable,
)
from electrical_project_analyzer.review.cable_check_context import (
    CableCheckContext,
)
from electrical_project_analyzer.review.cable_circuit_checks import (
    check_cable_type_data,
    check_cable_voltage_drop,
    check_mcb_against_cable_ampacity,
    check_motor_current_against_cable_ampacity,
    review_cable_circuit,
)
from electrical_project_analyzer.review.check_severity import (
    CheckSeverity,
)


@dataclass
class CableCircuitStub:
    page_number: int = 3
    circuit_name: str | None = "ODS-1000 Pump"
    motor_power_kw: float | None = 4.0
    motor_current_a: float | None = 7.23
    motor_voltage_v: float | None = 400.0
    motor_cable_section_mm2: float | None = 4.0
    motor_cable_type: str | None = "2XSLCH-JB"
    mcb_current_a: float | None = 25.0


def make_table(
    verification_status: str = "verified",
) -> CableAmpacityTable:
    return CableAmpacityTable(
        table_id="TEST-CU-XLPE-TRAY-3",
        verification_status=verification_status,
        source_reference="Approved test reference",
        installation_method="cable_tray",
        conductor_material="copper",
        insulation_material="xlpe_90c",
        loaded_conductors=3,
        reference_ambient_temperature_c=30.0,
        ambient_temperature_factors={
            30.0: 1.0,
        },
        ampacity_by_section_mm2={
            2.5: 30.0,
            4.0: 40.0,
        },
    )


def make_context(
    cable_length_m: float | None = 38.0,
) -> CableCheckContext:
    return CableCheckContext(
        installation_method="cable_tray",
        conductor_material="copper",
        insulation_material="xlpe_90c",
        ambient_temperature_c=30.0,
        grouping_factor=1.0,
        loaded_conductors=3,
        cable_length_m=cable_length_m,
    )


def test_motor_current_against_ampacity_returns_pass() -> None:
    result = check_motor_current_against_cable_ampacity(
        circuit=CableCircuitStub(),
        context=make_context(),
        tables=[make_table()],
    )

    assert result.rule_code == "CABLE_MOTOR_CURRENT_001"
    assert result.severity is CheckSeverity.PASS


def test_motor_current_against_ampacity_returns_error() -> None:
    circuit = CableCircuitStub(
        motor_current_a=45.0,
    )

    result = check_motor_current_against_cable_ampacity(
        circuit=circuit,
        context=make_context(),
        tables=[make_table()],
    )

    assert result.severity is CheckSeverity.ERROR


def test_motor_ampacity_uses_calculated_current_when_missing() -> None:
    circuit = CableCircuitStub(
        motor_current_a=None,
        motor_power_kw=4.0,
        motor_voltage_v=400.0,
    )

    result = check_motor_current_against_cable_ampacity(
        circuit=circuit,
        context=make_context(),
        tables=[make_table()],
    )

    assert result.severity is CheckSeverity.PASS
    assert "calculated current" in str(result.actual_value)


def test_motor_ampacity_returns_review_for_missing_context() -> None:
    result = check_motor_current_against_cable_ampacity(
        circuit=CableCircuitStub(),
        context=CableCheckContext(),
        tables=[make_table()],
    )

    assert result.severity is CheckSeverity.REVIEW
    assert "missing context" in str(result.expected_value)


def test_motor_ampacity_returns_review_for_unverified_table() -> None:
    result = check_motor_current_against_cable_ampacity(
        circuit=CableCircuitStub(),
        context=make_context(),
        tables=[make_table(verification_status="development")],
    )

    assert result.severity is CheckSeverity.REVIEW
    assert result.recommendation is not None


def test_mcb_against_ampacity_returns_pass() -> None:
    result = check_mcb_against_cable_ampacity(
        circuit=CableCircuitStub(mcb_current_a=25.0),
        context=make_context(),
        tables=[make_table()],
    )

    assert result.rule_code == "CABLE_MCB_001"
    assert result.severity is CheckSeverity.PASS


def test_mcb_against_ampacity_returns_error() -> None:
    result = check_mcb_against_cable_ampacity(
        circuit=CableCircuitStub(mcb_current_a=50.0),
        context=make_context(),
        tables=[make_table()],
    )

    assert result.severity is CheckSeverity.ERROR


def test_mcb_against_ampacity_returns_review_when_missing() -> None:
    result = check_mcb_against_cable_ampacity(
        circuit=CableCircuitStub(mcb_current_a=None),
        context=make_context(),
        tables=[make_table()],
    )

    assert result.severity is CheckSeverity.REVIEW


def test_cable_type_data_returns_pass_when_available() -> None:
    result = check_cable_type_data(CableCircuitStub(motor_cable_type="2XSLCH-JB"))

    assert result.severity is CheckSeverity.PASS
    assert result.actual_value == "2XSLCH-JB"


def test_cable_type_data_returns_review_when_missing() -> None:
    result = check_cable_type_data(CableCircuitStub(motor_cable_type="   "))

    assert result.severity is CheckSeverity.REVIEW


def test_voltage_drop_returns_pass() -> None:
    result = check_cable_voltage_drop(
        circuit=CableCircuitStub(),
        context=make_context(cable_length_m=38.0),
    )

    assert result.rule_code == "CABLE_VOLTAGE_DROP_001"
    assert result.severity is CheckSeverity.PASS


def test_voltage_drop_returns_warning() -> None:
    circuit = CableCircuitStub(
        motor_current_a=40.0,
        motor_cable_section_mm2=1.5,
    )

    result = check_cable_voltage_drop(
        circuit=circuit,
        context=make_context(cable_length_m=100.0),
    )

    assert result.severity is CheckSeverity.WARNING


def test_voltage_drop_returns_review_without_length() -> None:
    result = check_cable_voltage_drop(
        circuit=CableCircuitStub(),
        context=make_context(cable_length_m=None),
    )

    assert result.severity is CheckSeverity.REVIEW


def test_review_cable_circuit_runs_all_checks() -> None:
    results = review_cable_circuit(
        circuit=CableCircuitStub(),
        context=make_context(),
        tables=[make_table()],
    )

    assert [result.rule_code for result in results] == [
        "CABLE_MOTOR_CURRENT_001",
        "CABLE_MCB_001",
        "CABLE_TYPE_DATA_001",
        "CABLE_VOLTAGE_DROP_001",
    ]
