from dataclasses import dataclass
from enum import StrEnum


class EquipmentCategory(StrEnum):
    """Main electrical equipment categories."""

    MCB = "MCB"
    MCCB = "MCCB"
    RCD = "RCD"
    CONTACTOR = "CONTACTOR"
    OVERLOAD_RELAY = "OVERLOAD_RELAY"
    VFD = "VFD"
    MOTOR = "MOTOR"
    POWER_SUPPLY = "POWER_SUPPLY"
    PLC = "PLC"
    PLC_MODULE = "PLC_MODULE"
    RELAY = "RELAY"
    TRANSFORMER = "TRANSFORMER"
    SENSOR = "SENSOR"
    OTHER = "OTHER"


@dataclass(frozen=True)
class Equipment:
    """Represents an electrical equipment item."""

    tag: str
    category: EquipmentCategory
    manufacturer: str | None = None
    model: str | None = None
    description: str | None = None

    def __post_init__(self) -> None:
        if not self.tag.strip():
            raise ValueError("Equipment tag cannot be empty.")

        if self.manufacturer is not None:
            if not self.manufacturer.strip():
                raise ValueError("Manufacturer cannot be blank.")

        if self.model is not None:
            if not self.model.strip():
                raise ValueError("Model cannot be blank.")
