from electrical_project_analyzer.catalog.catalog_item import (
    CatalogItem,
)
from electrical_project_analyzer.domain.equipment import (
    Equipment,
)


class EquipmentCatalog:
    def __init__(
        self,
        items: list[CatalogItem],
    ) -> None:
        self._items = items

    def find_by_manufacturer_and_model(
        self,
        manufacturer: str,
        model: str,
    ) -> CatalogItem | None:
        manufacturer_key = _normalize_key(manufacturer)
        model_key = _normalize_key(model)

        for item in self._items:
            if _normalize_key(item.manufacturer) != manufacturer_key:
                continue

            if _normalize_key(item.model) != model_key:
                continue

            return item

        return None

    def enrich_equipment(
        self,
        equipment: Equipment,
    ) -> Equipment:
        if equipment.manufacturer is None:
            return equipment

        if equipment.model is None:
            return equipment

        catalog_item = self.find_by_manufacturer_and_model(
            manufacturer=equipment.manufacturer,
            model=equipment.model,
        )

        if catalog_item is None:
            return equipment

        return Equipment(
            tag=equipment.tag,
            category=catalog_item.category,
            manufacturer=catalog_item.manufacturer,
            model=catalog_item.model,
            description=catalog_item.description,
        )

    def enrich_equipment_list(
        self,
        equipment_list: list[Equipment],
    ) -> list[Equipment]:
        return [self.enrich_equipment(equipment) for equipment in equipment_list]


def _normalize_key(
    value: str,
) -> str:
    return value.strip().upper().replace(" ", "").replace("_", "-")
