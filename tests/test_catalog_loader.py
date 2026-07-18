from pathlib import Path

from electrical_project_analyzer.catalog.catalog_loader import (
    load_catalog_from_json,
)
from electrical_project_analyzer.domain.equipment import (
    EquipmentCategory,
)


def test_load_catalog_from_json(
    tmp_path: Path,
) -> None:
    catalog_file = tmp_path / "equipment_catalog.json"

    catalog_file.write_text(
        """
[
  {
    "manufacturer": "ABB",
    "model": "S203-C32",
    "category": "MCB",
    "description": "3-pole miniature circuit breaker"
  }
]
""",
        encoding="utf-8",
    )

    catalog_items = load_catalog_from_json(catalog_file)

    assert len(catalog_items) == 1
    assert catalog_items[0].manufacturer == "ABB"
    assert catalog_items[0].model == "S203-C32"
    assert catalog_items[0].category == EquipmentCategory.MCB
