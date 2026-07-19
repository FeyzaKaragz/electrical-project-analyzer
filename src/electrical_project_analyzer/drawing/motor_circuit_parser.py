import re

from electrical_project_analyzer.domain.motor_circuit_data import (
    MotorCircuitData,
)
from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.page_text import (
    get_page_text,
)
from electrical_project_analyzer.drawing.parser_utils import (
    find_first_float,
    find_first_group,
)

NUMBER_PATTERN = r"(\d+(?:[.,]\d+)?)"


def parse_motor_circuit(
    texts: list[DrawingText],
    page_number: int,
) -> MotorCircuitData:
    """Parse one motor circuit from one PDF page."""

    page_text = get_page_text(
        texts,
        page_number=page_number,
    )
    page_text = re.sub(
        r"\s+",
        " ",
        page_text,
    ).strip()

    motor_power_kw, motor_current_a = _extract_motor_power_and_current(page_text)

    vfd_power_kw, vfd_current_a = _extract_vfd_power_and_current(page_text)

    cable_cores, cable_section = _extract_motor_cable_size(page_text)

    return MotorCircuitData(
        page_number=page_number,
        circuit_name=_extract_circuit_name(page_text),
        motor_tag=find_first_group(
            page_text,
            r"(-\d+M\d+)\b",
        ),
        motor_power_kw=motor_power_kw,
        motor_current_a=motor_current_a,
        motor_voltage_v=_extract_motor_voltage(page_text),
        motor_cable_tag=find_first_group(
            page_text,
            r"(-\d+W1)\b",
        ),
        motor_cable_cores=cable_cores,
        motor_cable_section_mm2=cable_section,
        motor_cable_type=_extract_cable_type(page_text),
        mcb_tag=_extract_mcb_tag(page_text),
        mcb_current_a=_extract_mcb_current(page_text),
        mcb_curve=_extract_mcb_curve(page_text),
        mcb_model=_extract_mcb_model(page_text),
        elcb_tag=_extract_elcb_tag(page_text),
        elcb_current_a=_extract_elcb_current(page_text),
        elcb_residual_current_ma=(_extract_elcb_residual_current(page_text)),
        elcb_model=_extract_elcb_model(page_text),
        vfd_tag=_extract_vfd_tag(page_text),
        vfd_power_kw=vfd_power_kw,
        vfd_current_a=vfd_current_a,
        vfd_model=_extract_vfd_model(page_text),
    )


def _extract_circuit_name(
    text: str,
) -> str | None:
    match = re.search(
        r"Page\s+Name:\s+(.+?)\s+Rev\b",
        text,
        flags=re.IGNORECASE,
    )

    if match is not None:
        return match.group(1).strip()

    match = re.search(
        r"\+([A-Z0-9][A-Z0-9 \-]+Pump)\b",
        text,
        flags=re.IGNORECASE,
    )

    if match is None:
        return None

    return match.group(1).strip()


def _extract_motor_power_and_current(
    text: str,
) -> tuple[float | None, float | None]:
    match = re.search(
        rf"3P[~\s]*\d+(?:/\d+)?V.*?"
        rf"{NUMBER_PATTERN}\s*kW\s*/\s*"
        rf"{NUMBER_PATTERN}\s*A",
        text,
        flags=re.IGNORECASE,
    )

    if match is None:
        return None, None

    return (
        _to_float(match.group(1)),
        _to_float(match.group(2)),
    )


def _extract_motor_voltage(
    text: str,
) -> float | None:
    match = re.search(
        r"3P[~\s]*(?:\d+/)?(\d+)\s*V",
        text,
        flags=re.IGNORECASE,
    )

    if match is None:
        return None

    return _to_float(match.group(1))


def _extract_motor_cable_size(
    text: str,
) -> tuple[int | None, float | None]:
    match = re.search(
        rf"\b(\d+)\s*x\s*{NUMBER_PATTERN}\s*mm²",
        text,
        flags=re.IGNORECASE,
    )

    if match is None:
        return None, None

    return (
        int(match.group(1)),
        _to_float(match.group(2)),
    )


def _extract_cable_type(
    text: str,
) -> str | None:
    return find_first_group(
        text,
        r"\b(2XSLCH-JB)\b",
    )


def _extract_mcb_tag(
    text: str,
) -> str | None:
    return find_first_group(
        text,
        r"VFD\s+MCB.*?(-\d+F1)\b",
    )


def _extract_mcb_current(
    text: str,
) -> float | None:
    return find_first_float(
        text,
        rf"VFD\s+MCB.*?3x[A-Z]?{NUMBER_PATTERN}\s*A",
    )


def _extract_mcb_curve(
    text: str,
) -> str | None:
    return find_first_group(
        text,
        r"VFD\s+MCB.*?3x([A-Z])\d+(?:[.,]\d+)?A",
    )


def _extract_mcb_model(
    text: str,
) -> str | None:
    return find_first_group(
        text,
        r"\b(S20[13][A-Z]?-?[A-Z]\d+)\b",
    )


def _extract_elcb_tag(
    text: str,
) -> str | None:
    return find_first_group(
        text,
        r"Pump\s+ELCB.*?(-\d+F2)\b",
    )


def _extract_elcb_current(
    text: str,
) -> float | None:
    return find_first_float(
        text,
        rf"Pump\s+ELCB.*?4P\s+{NUMBER_PATTERN}\s*A",
    )


def _extract_elcb_residual_current(
    text: str,
) -> float | None:
    return find_first_float(
        text,
        rf"Pump\s+ELCB.*?{NUMBER_PATTERN}\s*mA",
    )


def _extract_elcb_model(
    text: str,
) -> str | None:
    return find_first_group(
        text,
        r"\b(F204\s+B-\d+/0[.,]03)\b",
    )


def _extract_vfd_tag(
    text: str,
) -> str | None:
    return find_first_group(
        text,
        r"(-\d+T1)\s+WD\d+",
    )


def _extract_vfd_power_and_current(
    text: str,
) -> tuple[float | None, float | None]:
    match = re.search(
        rf"\b{NUMBER_PATTERN}\s*kW\s+"
        rf"{NUMBER_PATTERN}\s*A\s+ProfiNet\b",
        text,
        flags=re.IGNORECASE,
    )

    if match is None:
        return None, None

    return (
        _to_float(match.group(1)),
        _to_float(match.group(2)),
    )


def _extract_vfd_model(
    text: str,
) -> str | None:
    return find_first_group(
        text,
        r"\b(WD770-[A-Z0-9\-]+)\b",
    )


def _to_float(
    value: str,
) -> float:
    return float(value.replace(",", "."))
