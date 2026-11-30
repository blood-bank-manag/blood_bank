
import sqlite3
from pathlib import Path


# Default database path
DB_PATH: str = "blood_bank.db"


def set_db_path(path: str | Path) -> None:
    global DB_PATH
    DB_PATH = str(path)


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)

    # Access columns by name instead of index
    conn.row_factory = sqlite3.Row

    # Enable foreign key constraints
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db() -> None:
    # Locate and read the SQL schema file
    schema_path: Path = Path(__file__).parent / "schema.sql"

    with open(schema_path, "r", encoding="utf-8") as file:
        schema_sql: str = file.read()

    conn = get_connection()

    try:
        conn.executescript(schema_sql)
        conn.commit()

    finally:
        conn.close()


def row_to_dict(row: sqlite3.Row | None) -> dict | None:
    if row is None:
        return None

    return dict(row)


def rows_to_dicts(rows: list[sqlite3.Row]) -> list[dict]:
    return [dict(row) for row in rows]
