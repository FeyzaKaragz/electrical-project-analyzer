from math import acos, tan

from electrical_project_analyzer.domain.load import Load


def calculate_active_power_kw(load: Load) -> float:
    """Return active power in kW."""

    return round(load.power_kw, 3)


def calculate_input_power_kw(load: Load) -> float:
    """Calculate required electrical input power in kW."""

    input_power = load.power_kw / load.efficiency

    return round(input_power, 3)


def calculate_apparent_power_kva(load: Load) -> float:
    """Calculate apparent power in kVA."""

    active_input_power = calculate_input_power_kw(load)

    apparent_power = active_input_power / load.power_factor

    return round(apparent_power, 3)


def calculate_reactive_power_kvar(load: Load) -> float:
    """Calculate reactive power in kvar."""

    active_input_power = calculate_input_power_kw(load)

    phase_angle = acos(load.power_factor)

    reactive_power = active_input_power * tan(phase_angle)

    return round(reactive_power, 3)


def calculate_demand_power_kw(load: Load) -> float:
    """Calculate demand power in kW."""

    input_power = calculate_input_power_kw(load)

    demand_power = input_power * load.demand_factor

    return round(demand_power, 3)
