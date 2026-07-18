from pathlib import Path

from electrical_project_analyzer.catalog.catalog_item import (
    CatalogItem,
)
from electrical_project_analyzer.catalog.catalog_normalization import (
    normalize_catalog_key,
)
from electrical_project_analyzer.catalog.sqlite_database import (
    create_connection,
    initialize_database,
)
from electrical_project_analyzer.domain.equipment import (
    EquipmentCategory,
)


class SQLiteCatalogRepository:
    def __init__(
        self,
        database_path: Path,
    ) -> None:
        self._database_path = database_path

        initialize_database(database_path)

    def add(
        self,
        item: CatalogItem,
    ) -> None:
        """Insert or update a catalog item."""

        manufacturer_key = normalize_catalog_key(item.manufacturer)
        model_key = normalize_catalog_key(item.model)

        query = """
        INSERT INTO equipment_catalog (
            manufacturer,
            model,
            category,
            description,
            manufacturer_key,
            model_key
        )
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(manufacturer_key, model_key)
        DO UPDATE SET
            manufacturer = excluded.manufacturer,
            model = excluded.model,
            category = excluded.category,
            description = excluded.description;
        """

        values = (
            item.manufacturer,
            item.model,
            item.category.value,
            item.description,
            manufacturer_key,
            model_key,
        )

        with create_connection(self._database_path) as connection:
            connection.execute(
                query,
                values,
            )
            connection.commit()

    def add_many(
        self,
        items: list[CatalogItem],
    ) -> None:
        """Insert or update multiple catalog items."""

        for item in items:
            self.add(item)

    def find_by_manufacturer_and_model(
        self,
        manufacturer: str,
        model: str,
    ) -> CatalogItem | None:
        """Find one catalog item by manufacturer and model."""

        manufacturer_key = normalize_catalog_key(manufacturer)
        model_key = normalize_catalog_key(model)

        query = """
        SELECT
            manufacturer,
            model,
            category,
            description
        FROM equipment_catalog
        WHERE manufacturer_key = ?
          AND model_key = ?;
        """

        with create_connection(self._database_path) as connection:
            row = connection.execute(
                query,
                (
                    manufacturer_key,
                    model_key,
                ),
            ).fetchone()

        if row is None:
            return None

        return CatalogItem(
            manufacturer=row["manufacturer"],
            model=row["model"],
            category=EquipmentCategory(row["category"]),
            description=row["description"],
        )

    def get_all(
        self,
    ) -> list[CatalogItem]:
        """Return all catalog items."""

        query = """
        SELECT
            manufacturer,
            model,
            category,
            description
        FROM equipment_catalog
        ORDER BY manufacturer, model;
        """

        with create_connection(self._database_path) as connection:
            rows = connection.execute(query).fetchall()

        return [
            CatalogItem(
                manufacturer=row["manufacturer"],
                model=row["model"],
                category=EquipmentCategory(row["category"]),
                description=row["description"],
            )
            for row in rows
        ]

    def count(
        self,
    ) -> int:
        """Return total number of catalog items."""

        query = """
        SELECT COUNT(*) AS item_count
        FROM equipment_catalog;
        """

        with create_connection(self._database_path) as connection:
            row = connection.execute(query).fetchone()

        return int(row["item_count"])
