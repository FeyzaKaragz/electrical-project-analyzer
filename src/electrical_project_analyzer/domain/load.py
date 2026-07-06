from dataclasses import dataclass
from enum import StrEnum


class SupplyType(StrEnum):
    """Supported electrical supply types."""

    AC_SINGLE_PHASE = "1AC"
    AC_THREE_PHASE = "3AC"
    DC = "DC"


@dataclass(frozen=True)
class Load:
    """Represents an electrical load."""

    tag: str
    description: str
    power_kw: float
    voltage_v: float
    supply_type: SupplyType
    power_factor: float = 1.0
    efficiency: float = 1.0
    demand_factor: float = 1.0

    def __post_init__(self) -> None:
        if not self.tag.strip():
            raise ValueError("Tag cannot be empty.")

        if self.power_kw <= 0:
            raise ValueError("Power must be greater than zero.")

        if self.voltage_v <= 0:
            raise ValueError("Voltage must be greater than zero.")

        if not 0 < self.power_factor <= 1:
            raise ValueError("Power factor must be between 0 and 1.")

        if not 0 < self.efficiency <= 1:
            raise ValueError("Efficiency must be between 0 and 1.")
        if not 0 < self.demand_factor <= 1:
            raise ValueError("Demand factor must be between 0 and 1.")
