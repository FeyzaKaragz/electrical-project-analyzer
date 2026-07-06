from math import sqrt

from electrical_project_analyzer.domain.load import Load, SupplyType


def calculate_current(load: Load) -> float:
    """Calculate load current in amperes."""

    power_w = load.power_kw * 1000

    if load.supply_type == SupplyType.AC_THREE_PHASE:
        current = power_w / (
            sqrt(3) * load.voltage_v * load.power_factor * load.efficiency
        )

    elif load.supply_type == SupplyType.AC_SINGLE_PHASE:
        current = power_w / (load.voltage_v * load.power_factor * load.efficiency)

    elif load.supply_type == SupplyType.DC:
        current = power_w / (load.voltage_v * load.efficiency)

    else:
        raise ValueError(f"Unsupported supply type: {load.supply_type}")

    return round(current, 2)
