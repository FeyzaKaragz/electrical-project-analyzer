from dataclasses import dataclass

from electrical_project_analyzer.domain.equipment import (
    EquipmentCategory,
)


@dataclass(frozen=True)
class CatalogItem:
    manufacturer: str
    model: str
    category: EquipmentCategory
    description: str | None = None

    def __post_init__(self) -> None:
        if not self.manufacturer.strip():
            raise ValueError("Manufacturer cannot be empty.")

        if not self.model.strip():
            raise ValueError("Model cannot be empty.")
