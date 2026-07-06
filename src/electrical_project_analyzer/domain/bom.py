from dataclasses import dataclass

from electrical_project_analyzer.domain.equipment import (
    EquipmentCategory,
)


@dataclass(frozen=True)
class BomItem:
    """Represents one grouped BOM row."""

    manufacturer: str
    model: str
    category: EquipmentCategory
    description: str | None
    quantity: int

    def __post_init__(self) -> None:
        if not self.manufacturer.strip():
            raise ValueError("BOM manufacturer cannot be empty.")

        if not self.model.strip():
            raise ValueError("BOM model cannot be empty.")

        if self.quantity <= 0:
            raise ValueError("BOM quantity must be greater than zero.")
