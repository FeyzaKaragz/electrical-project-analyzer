from pathlib import Path

from electrical_project_analyzer.catalog.catalog_migration import (
    migrate_json_catalog_to_sqlite,
)


def main() -> None:
    json_path = Path("data/catalog/equipment_catalog.json")

    database_path = Path("data/catalog/equipment_catalog.db")

    item_count = migrate_json_catalog_to_sqlite(
        json_path=json_path,
        database_path=database_path,
    )

    print()
    print("CATALOG MIGRATION")
    print("=" * 60)
    print(f"JSON source: {json_path}")
    print(f"SQLite database: {database_path}")
    print(f"Catalog item count: {item_count}")


if __name__ == "__main__":
    main()
