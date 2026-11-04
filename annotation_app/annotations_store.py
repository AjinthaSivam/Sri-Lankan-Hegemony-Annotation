"""SQLite persistence for flattened annotation records.

The column order and names follow config.HEADERS, the canonical Google Sheet
schema. IAA reviews remain in their own database and are not mixed with these
annotation rows.
"""

import sqlite3

from config import BASE_DIR, HEADERS


ANNOTATIONS_DB_PATH = BASE_DIR / "data" / "annotations.db"
TABLE_NAME = "annotations"


def _connect():
    ANNOTATIONS_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(ANNOTATIONS_DB_PATH)
    conn.row_factory = sqlite3.Row
    _ensure_schema(conn)
    return conn


def _ensure_schema(conn):
    # Header values are maintained locally in config.py and are SQL identifiers.
    columns = [f'"{header}" TEXT' for header in HEADERS if header != "id"]
    conn.execute(
        f'''CREATE TABLE IF NOT EXISTS "{TABLE_NAME}" (
            "id" TEXT PRIMARY KEY,
            {", ".join(columns)}
        )'''
    )

    existing = {
        row["name"] for row in conn.execute(f'PRAGMA table_info("{TABLE_NAME}")')
    }
    for header in HEADERS:
        if header not in existing and header != "id":
            conn.execute(f'ALTER TABLE "{TABLE_NAME}" ADD COLUMN "{header}" TEXT')
    conn.commit()


def initialize_annotation_storage():
    with _connect():
        return str(ANNOTATIONS_DB_PATH)


def upsert_annotation_row(row):
    if len(row) != len(HEADERS):
        raise ValueError(f"Annotation row length {len(row)} != header length {len(HEADERS)}")
    placeholders = ", ".join("?" for _ in HEADERS)
    updates = ", ".join(f'"{header}" = excluded."{header}"' for header in HEADERS if header != "id")
    with _connect() as conn:
        conn.execute(
            f'''INSERT INTO "{TABLE_NAME}" ({", ".join(f'"{h}"' for h in HEADERS)})
                VALUES ({placeholders})
                ON CONFLICT("id") DO UPDATE SET {updates}''',
            row,
        )

