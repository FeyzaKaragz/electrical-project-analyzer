from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.motor_circuit_parser import (
    parse_motor_circuit,
)


def test_parse_ods_1000_motor_circuit() -> None:
    text = """
    +ODS 1000 Pump
    ODS-1000 Pump VFD MCB
    3xC25A, 6kA
    S203-C25
    ABB
    -3F1
    -3W1
    4x4mm²
    2XSLCH-JB
    ODS-1000 Pump
    3P~690/400V 50Hz
    4kW / 7.23A
    -3M1
    ODS-1000 Pump ELCB
    4P 25A 30mA
    F204 B-25/0.03
    ABB
    -3F2
    -3T1 WD770-13A-4
    5.5kW 13A
    ProfiNet
    Page Name: ODS-1000 Pump
    Rev 0.00
    """

    drawing_text = DrawingText(
        text=text,
        page_number=5,
        x0=0,
        y0=0,
        x1=100,
        y1=20,
    )

    circuit = parse_motor_circuit(
        texts=[drawing_text],
        page_number=5,
    )

    assert circuit.circuit_name == "ODS-1000 Pump"
    assert circuit.motor_tag == "-3M1"
    assert circuit.motor_power_kw == 4.0
    assert circuit.motor_current_a == 7.23
    assert circuit.motor_voltage_v == 400.0

    assert circuit.motor_cable_tag == "-3W1"
    assert circuit.motor_cable_cores == 4
    assert circuit.motor_cable_section_mm2 == 4.0
    assert circuit.motor_cable_type == "2XSLCH-JB"

    assert circuit.mcb_tag == "-3F1"
    assert circuit.mcb_current_a == 25.0
    assert circuit.mcb_curve == "C"
    assert circuit.mcb_model == "S203-C25"

    assert circuit.elcb_tag == "-3F2"
    assert circuit.elcb_current_a == 25.0
    assert circuit.elcb_residual_current_ma == 30.0
    assert circuit.elcb_model == "F204 B-25/0.03"

    assert circuit.vfd_tag == "-3T1"
    assert circuit.vfd_power_kw == 5.5
    assert circuit.vfd_current_a == 13.0
    assert circuit.vfd_model == "WD770-13A-4"
