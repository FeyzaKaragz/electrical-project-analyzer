import json
from pathlib import Path

from electrical_project_analyzer.catalog.catalog_item import (
    CatalogItem,
)
from electrical_project_analyzer.domain.equipment import (
    EquipmentCategory,
)


def load_catalog_from_json(
    file_path: Path,
) -> list[CatalogItem]:
    if not file_path.exists():
        raise FileNotFoundError(file_path)

    with file_path.open(
        mode="r",
        encoding="utf-8",
    ) as file:
        raw_items = json.load(file)

    catalog_items: list[CatalogItem] = []

    for raw_item in raw_items:
        catalog_items.append(
            CatalogItem(
                manufacturer=raw_item["manufacturer"],
                model=raw_item["model"],
                category=EquipmentCategory(raw_item["category"]),
                description=raw_item.get("description"),
            )
        )

    return catalog_items
