from electrical_project_analyzer.catalog.sqlite_catalog_repository import (
    SQLiteCatalogRepository,
)
from electrical_project_analyzer.domain.equipment import (
    Equipment,
)


class SQLiteEquipmentCatalog:
    def __init__(
        self,
        repository: SQLiteCatalogRepository,
    ) -> None:
        self._repository = repository

    def enrich_equipment(
        self,
        equipment: Equipment,
    ) -> Equipment:
        if equipment.manufacturer is None:
            return equipment

        if equipment.model is None:
            return equipment

        catalog_item = self._repository.find_by_manufacturer_and_model(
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
