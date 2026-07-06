from dataclasses import dataclass


@dataclass(frozen=True)
class LoadSummary:
    """Aggregated project load calculation result."""

    total_installed_power_kw: float
    total_input_power_kw: float
    total_demand_power_kw: float
    total_apparent_power_kva: float
    total_reactive_power_kvar: float
    circuit_count: int
