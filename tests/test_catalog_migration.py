from pathlib import Path

from electrical_project_analyzer.catalog.catalog_migration import (
    migrate_json_catalog_to_sqlite,
)
from electrical_project_analyzer.catalog.sqlite_catalog_repository import (
    SQLiteCatalogRepository,
)


def test_migrate_json_catalog_to_sqlite(
    tmp_path: Path,
) -> None:
    json_path = tmp_path / "catalog.json"
    database_path = tmp_path / "catalog.db"

    json_path.write_text(
        """
[
  {
    "manufacturer": "ABB",
    "model": "S203-C32",
    "category": "MCB",
    "description": "3-pole miniature circuit breaker"
  },
  {
    "manufacturer": "DANFOSS",
    "model": "FC-280",
    "category": "VFD",
    "description": "Frequency converter"
  }
]
""",
        encoding="utf-8",
    )

    item_count = migrate_json_catalog_to_sqlite(
        json_path=json_path,
        database_path=database_path,
    )

    repository = SQLiteCatalogRepository(database_path)

    assert item_count == 2
    assert repository.count() == 2
