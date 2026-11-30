# connection.py -> Eyad

import sqlite3
from pathlib import Path


# Default database path
DB_PATH = "blood_bank.db"


def set_db_path(path):
    global DB_PATH
    DB_PATH = str(path)


def get_connection():
    conn = sqlite3.connect(DB_PATH)

    # Access columns by name instead of index
    conn.row_factory = sqlite3.Row

    # Enable foreign key constraints
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db():
    # Locate and read the SQL schema file
    schema_path = Path(__file__).parent / "schema.sql"

    with open(schema_path, "r", encoding="utf-8") as file:
        schema_sql = file.read()

    conn = get_connection()

    try:
        # Execute all SQL statements in the schema file
        conn.executescript(schema_sql)
        conn.commit()

    finally:
        # Always close the database connection
        conn.close()


def row_to_dict(row):
    if row is None:
        return None

    return dict(row)


def rows_to_dicts(rows):
    return [dict(row) for row in rows]
