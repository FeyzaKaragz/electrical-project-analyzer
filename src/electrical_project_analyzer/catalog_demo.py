from pathlib import Path

from electrical_project_analyzer.catalog.sqlite_catalog_repository import (
    SQLiteCatalogRepository,
)


def main() -> None:
    database_path = Path("data/catalog/equipment_catalog.db")

    repository = SQLiteCatalogRepository(database_path)

    items = repository.get_all()

    print()
    print("EQUIPMENT CATALOG")
    print("=" * 80)
    print(f"Database: {database_path}")
    print(f"Item count: {repository.count()}")

    print()

    for item in items:
        print(
            f"{item.manufacturer:<18}"
            f"{item.model:<30}"
            f"{item.category.value:<20}"
            f"{item.description or '-'}"
        )


if __name__ == "__main__":
    main()
