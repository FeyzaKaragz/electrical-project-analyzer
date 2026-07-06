from collections import defaultdict

from electrical_project_analyzer.domain.bom import (
    BomItem,
)
from electrical_project_analyzer.domain.equipment import (
    Equipment,
)


def create_bom(
    equipment_list: list[Equipment],
) -> list[BomItem]:
    """Group equipment instances into BOM rows."""

    grouped: dict[
        tuple[str, str, object],
        list[Equipment],
    ] = defaultdict(list)

    for equipment in equipment_list:
        if equipment.manufacturer is None:
            continue

        if equipment.model is None:
            continue

        key = (
            equipment.manufacturer.strip().upper(),
            equipment.model.strip().upper(),
            equipment.category,
        )

        grouped[key].append(equipment)

    bom_items: list[BomItem] = []

    for equipment_group in grouped.values():
        first = equipment_group[0]

        bom_items.append(
            BomItem(
                manufacturer=first.manufacturer or "",
                model=first.model or "",
                category=first.category,
                description=first.description,
                quantity=len(equipment_group),
            )
        )

    return sorted(
        bom_items,
        key=lambda item: (
            item.manufacturer.upper(),
            item.model.upper(),
        ),
    )
