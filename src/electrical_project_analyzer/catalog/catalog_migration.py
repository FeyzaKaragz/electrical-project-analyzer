from pathlib import Path

from electrical_project_analyzer.catalog.catalog_loader import (
    load_catalog_from_json,
)
from electrical_project_analyzer.catalog.sqlite_catalog_repository import (
    SQLiteCatalogRepository,
)


def migrate_json_catalog_to_sqlite(
    json_path: Path,
    database_path: Path,
) -> int:
    """Migrate catalog items from JSON to SQLite."""

    catalog_items = load_catalog_from_json(json_path)

    repository = SQLiteCatalogRepository(database_path)

    repository.add_many(catalog_items)

    return repository.count()
