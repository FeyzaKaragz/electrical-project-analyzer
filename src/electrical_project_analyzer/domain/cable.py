from dataclasses import dataclass
from enum import StrEnum


class ConductorMaterial(StrEnum):
    """Supported conductor materials."""

    COPPER = "CU"
    ALUMINUM = "AL"


class CableInsulation(StrEnum):
    """Basic cable insulation categories."""

    PVC = "PVC"
    XLPE = "XLPE"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class Cable:
    """Represents an electrical cable."""

    tag: str
    cores: int
    section_mm2: float
    material: ConductorMaterial
    insulation: CableInsulation
    length_m: float | None = None
    cable_type: str | None = None

    def __post_init__(self) -> None:
        if not self.tag.strip():
            raise ValueError("Cable tag cannot be empty.")

        if self.cores <= 0:
            raise ValueError("Cable core count must be greater than zero.")

        if self.section_mm2 <= 0:
            raise ValueError("Cable section must be greater than zero.")

        if self.length_m is not None:
            if self.length_m <= 0:
                raise ValueError("Cable length must be greater than zero.")
