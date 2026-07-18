import sqlite3
from pathlib import Path

CREATE_EQUIPMENT_CATALOG_TABLE = """
CREATE TABLE IF NOT EXISTS equipment_catalog (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    manufacturer TEXT NOT NULL,
    model TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT,
    manufacturer_key TEXT NOT NULL,
    model_key TEXT NOT NULL,
    UNIQUE(manufacturer_key, model_key)
);
"""


CREATE_MANUFACTURER_INDEX = """
CREATE INDEX IF NOT EXISTS idx_equipment_manufacturer
ON equipment_catalog(manufacturer_key);
"""


CREATE_MODEL_INDEX = """
CREATE INDEX IF NOT EXISTS idx_equipment_model
ON equipment_catalog(model_key);
"""


def create_connection(
    database_path: Path,
) -> sqlite3.Connection:
    """Create a SQLite database connection."""

    database_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    connection = sqlite3.connect(database_path)

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database(
    database_path: Path,
) -> None:
    """Create database tables and indexes."""

    with create_connection(database_path) as connection:
        connection.execute(CREATE_EQUIPMENT_CATALOG_TABLE)
        connection.execute(CREATE_MANUFACTURER_INDEX)
        connection.execute(CREATE_MODEL_INDEX)

        connection.commit()
