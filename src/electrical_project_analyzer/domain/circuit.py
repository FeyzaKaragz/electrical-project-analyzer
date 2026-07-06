from dataclasses import dataclass, field

from electrical_project_analyzer.domain.cable import Cable
from electrical_project_analyzer.domain.equipment import (
    Equipment,
)
from electrical_project_analyzer.domain.load import Load


@dataclass
class Circuit:
    """Represents an electrical circuit."""

    circuit_id: str
    description: str
    load: Load
    cable: Cable | None = None
    protection_device: Equipment | None = None
    equipment: list[Equipment] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.circuit_id.strip():
            raise ValueError("Circuit ID cannot be empty.")

    def add_equipment(
        self,
        equipment: Equipment,
    ) -> None:
        self.equipment.append(equipment)
