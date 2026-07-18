from pathlib import Path

from electrical_project_analyzer.catalog.catalog_item import (
    CatalogItem,
)
from electrical_project_analyzer.catalog.sqlite_catalog_repository import (
    SQLiteCatalogRepository,
)
from electrical_project_analyzer.domain.equipment import (
    EquipmentCategory,
)


def test_add_and_find_catalog_item(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "catalog.db"

    repository = SQLiteCatalogRepository(database_path)

    item = CatalogItem(
        manufacturer="ABB",
        model="S203-C32",
        category=EquipmentCategory.MCB,
        description="3-pole miniature circuit breaker",
    )

    repository.add(item)

    result = repository.find_by_manufacturer_and_model(
        manufacturer="abb",
        model="s203_c32",
    )

    assert result is not None
    assert result.manufacturer == "ABB"
    assert result.model == "S203-C32"
    assert result.category == EquipmentCategory.MCB


def test_add_existing_item_updates_record(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "catalog.db"

    repository = SQLiteCatalogRepository(database_path)

    first_item = CatalogItem(
        manufacturer="ABB",
        model="S203-C32",
        category=EquipmentCategory.OTHER,
        description="Old description",
    )

    updated_item = CatalogItem(
        manufacturer="ABB",
        model="S203-C32",
        category=EquipmentCategory.MCB,
        description="Updated description",
    )

    repository.add(first_item)
    repository.add(updated_item)

    result = repository.find_by_manufacturer_and_model(
        manufacturer="ABB",
        model="S203-C32",
    )

    assert result is not None
    assert result.category == EquipmentCategory.MCB
    assert result.description == "Updated description"
    assert repository.count() == 1


def test_get_all_catalog_items(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "catalog.db"

    repository = SQLiteCatalogRepository(database_path)

    repository.add_many(
        [
            CatalogItem(
                manufacturer="ABB",
                model="S203-C32",
                category=EquipmentCategory.MCB,
            ),
            CatalogItem(
                manufacturer="SIEMENS",
                model="6ES7214-1AG40-0XB0",
                category=EquipmentCategory.PLC,
            ),
        ]
    )

    items = repository.get_all()

    assert len(items) == 2
    assert repository.count() == 2
