from electrical_project_analyzer.catalog.catalog_item import (
    CatalogItem,
)
from electrical_project_analyzer.catalog.equipment_catalog import (
    EquipmentCatalog,
)
from electrical_project_analyzer.domain.equipment import (
    Equipment,
    EquipmentCategory,
)


def test_find_catalog_item_by_manufacturer_and_model() -> None:
    catalog = EquipmentCatalog(
        items=[
            CatalogItem(
                manufacturer="ABB",
                model="S203-C32",
                category=EquipmentCategory.MCB,
                description="3-pole miniature circuit breaker",
            )
        ]
    )

    item = catalog.find_by_manufacturer_and_model(
        manufacturer="abb",
        model="s203-c32",
    )

    assert item is not None
    assert item.manufacturer == "ABB"
    assert item.model == "S203-C32"


def test_enrich_equipment_from_catalog() -> None:
    catalog = EquipmentCatalog(
        items=[
            CatalogItem(
                manufacturer="ABB",
                model="S203-C32",
                category=EquipmentCategory.MCB,
                description="3-pole miniature circuit breaker",
            )
        ]
    )

    equipment = Equipment(
        tag="-Q1",
        category=EquipmentCategory.OTHER,
        manufacturer="abb",
        model="s203-c32",
        description=None,
    )

    enriched = catalog.enrich_equipment(equipment)

    assert enriched.category == EquipmentCategory.MCB
    assert enriched.manufacturer == "ABB"
    assert enriched.model == "S203-C32"
    assert enriched.description == "3-pole miniature circuit breaker"


def test_unknown_equipment_returns_original() -> None:
    catalog = EquipmentCatalog(items=[])

    equipment = Equipment(
        tag="-Q1",
        category=EquipmentCategory.OTHER,
        manufacturer="ABB",
        model="UNKNOWN",
        description=None,
    )

    enriched = catalog.enrich_equipment(equipment)

    assert enriched == equipment
