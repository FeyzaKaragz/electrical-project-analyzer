import pytest

from electrical_project_analyzer.domain.motor_circuit_data import (
    MotorCircuitData,
)


def test_create_motor_circuit_data() -> None:
    circuit = MotorCircuitData(
        page_number=5,
        circuit_name="ODS-1000 Pump",
        motor_tag="-3M1",
        motor_power_kw=4.0,
        motor_current_a=7.23,
        motor_voltage_v=400.0,
        motor_cable_tag="-3W1",
        motor_cable_cores=4,
        motor_cable_section_mm2=4.0,
        motor_cable_type="2XSLCH-JB",
        mcb_tag="-3F1",
        mcb_current_a=25.0,
        mcb_curve="C",
        mcb_model="S203-C25",
        elcb_tag="-3F2",
        elcb_current_a=25.0,
        elcb_residual_current_ma=30.0,
        elcb_model="F204 B-25/0.03",
        vfd_tag="-3T1",
        vfd_power_kw=5.5,
        vfd_current_a=13.0,
        vfd_model="WD770-13A-4",
    )

    assert circuit.motor_power_kw == 4.0
    assert circuit.motor_current_a == 7.23
    assert circuit.motor_cable_section_mm2 == 4.0
    assert circuit.mcb_current_a == 25.0
    assert circuit.vfd_power_kw == 5.5


def test_reject_invalid_page_number() -> None:
    with pytest.raises(
        ValueError,
        match="Page number must be greater than zero",
    ):
        MotorCircuitData(
            page_number=0,
        )
