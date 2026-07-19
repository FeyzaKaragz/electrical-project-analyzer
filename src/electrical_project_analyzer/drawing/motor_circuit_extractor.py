from electrical_project_analyzer.domain.motor_circuit_data import (
    MotorCircuitData,
)
from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.motor_circuit_parser import (
    parse_motor_circuit,
)
from electrical_project_analyzer.drawing.page_text import (
    get_page_text,
)


def extract_motor_circuits(
    texts: list[DrawingText],
) -> list[MotorCircuitData]:
    """Extract motor circuits from all suitable PDF pages."""

    page_numbers = sorted({item.page_number for item in texts})

    circuits: list[MotorCircuitData] = []

    for page_number in page_numbers:
        page_text = get_page_text(
            texts,
            page_number,
        )

        if not _is_motor_page(page_text):
            continue

        circuit = parse_motor_circuit(
            texts=texts,
            page_number=page_number,
        )

        circuits.append(circuit)

    return circuits


def _is_motor_page(
    page_text: str,
) -> bool:
    normalized = page_text.upper()

    has_motor_power = "KW /" in normalized or "KW/" in normalized

    has_motor_tag = "M1" in normalized

    has_three_phase = "3P~" in normalized

    return has_motor_power and has_motor_tag and has_three_phase
