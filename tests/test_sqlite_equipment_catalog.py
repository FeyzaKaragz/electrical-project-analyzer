from pathlib import Path

from electrical_project_analyzer.catalog.catalog_item import (
    CatalogItem,
)
from electrical_project_analyzer.catalog.sqlite_catalog_repository import (
    SQLiteCatalogRepository,
)
from electrical_project_analyzer.catalog.sqlite_equipment_catalog import (
    SQLiteEquipmentCatalog,
)
from electrical_project_analyzer.domain.equipment import (
    Equipment,
    EquipmentCategory,
)


def test_enrich_equipment_using_sqlite_catalog(
    tmp_path: Path,
) -> None:
    repository = SQLiteCatalogRepository(tmp_path / "catalog.db")

    repository.add(
        CatalogItem(
            manufacturer="ABB",
            model="S203-C32",
            category=EquipmentCategory.MCB,
            description="3-pole miniature circuit breaker",
        )
    )

    catalog = SQLiteEquipmentCatalog(repository)

    equipment = Equipment(
        tag="-Q1",
        category=EquipmentCategory.OTHER,
        manufacturer="abb",
        model="s203_c32",
        description=None,
    )

    enriched = catalog.enrich_equipment(equipment)

    assert enriched.category == EquipmentCategory.MCB
    assert enriched.manufacturer == "ABB"
    assert enriched.model == "S203-C32"
    assert enriched.description == "3-pole miniature circuit breaker"
