from dataclasses import dataclass
from math import sqrt

CONDUCTOR_RESISTIVITY_OHM_MM2_PER_M = {
    "aluminum": 0.0282,
    "copper": 0.0175,
}


def _normalize_material(value: str) -> str:
    return value.strip().casefold()


@dataclass(frozen=True, slots=True)
class VoltageDropCalculation:
    """Approximate resistive voltage drop for a three-phase circuit."""

    conductor_resistance_ohm: float
    voltage_drop_v: float
    voltage_drop_percent: float


def calculate_three_phase_resistive_voltage_drop(
    current_a: float,
    voltage_v: float,
    cable_length_m: float,
    cable_section_mm2: float,
    conductor_material: str,
) -> VoltageDropCalculation:
    """Calculate a first-pass three-phase resistive voltage drop."""

    if current_a <= 0:
        raise ValueError("Current must be greater than zero.")

    if voltage_v <= 0:
        raise ValueError("Voltage must be greater than zero.")

    if cable_length_m <= 0:
        raise ValueError("Cable length must be greater than zero.")

    if cable_section_mm2 <= 0:
        raise ValueError("Cable section must be greater than zero.")

    material_key = _normalize_material(conductor_material)

    try:
        resistivity = CONDUCTOR_RESISTIVITY_OHM_MM2_PER_M[material_key]
    except KeyError as error:
        raise ValueError(
            f"Unsupported conductor material: {conductor_material}."
        ) from error

    conductor_resistance_ohm = resistivity * cable_length_m / cable_section_mm2

    voltage_drop_v = sqrt(3) * current_a * conductor_resistance_ohm

    voltage_drop_percent = voltage_drop_v / voltage_v * 100

    return VoltageDropCalculation(
        conductor_resistance_ohm=(conductor_resistance_ohm),
        voltage_drop_v=voltage_drop_v,
        voltage_drop_percent=(voltage_drop_percent),
    )
