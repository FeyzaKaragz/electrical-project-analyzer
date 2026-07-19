from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.motor_circuit_extractor import (
    extract_motor_circuits,
)


def test_extract_motor_circuits() -> None:
    motor_page = DrawingText(
        text=(
            "ODS-1000 Pump "
            "3P~400V 50Hz "
            "4kW / 7.23A "
            "-3M1 "
            "VFD MCB 3xC25A "
            "S203-C25 "
            "-3F1 "
            "4x4mm² "
            "2XSLCH-JB "
            "-3W1 "
            "Page Name: ODS-1000 Pump Rev"
        ),
        page_number=5,
        x0=0,
        y0=0,
        x1=100,
        y1=20,
    )

    non_motor_page = DrawingText(
        text="Summary Total Power 12.5kW",
        page_number=2,
        x0=0,
        y0=0,
        x1=100,
        y1=20,
    )

    circuits = extract_motor_circuits(
        [
            motor_page,
            non_motor_page,
        ]
    )

    assert len(circuits) == 1
    assert circuits[0].page_number == 5
    assert circuits[0].motor_power_kw == 4.0
