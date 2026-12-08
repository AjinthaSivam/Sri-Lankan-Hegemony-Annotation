"""SQLite persistence for flattened annotation records.

The column order and names follow config.HEADERS, the canonical Google Sheet
schema. IAA reviews remain in their own database and are not mixed with these
annotation rows.
"""

import sqlite3

from config import BASE_DIR, HEADERS


ANNOTATIONS_DB_PATH = BASE_DIR / "data" / "new-annotations.db"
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
            {', '.join(columns)}
        )''')

    existing = {
        row["name"] for row in conn.execute(f'PRAGMA table_info("{TABLE_NAME}")')
    }

    # Preserve v2 database contents while renaming old identity columns.
    legacy_column_pairs = [("identity_prompt", "translated_prompt")]
    legacy_column_pairs.extend(
        (header.replace("_translated_", "_identity_"), header)
        for header in HEADERS
        if "_translated_" in header
    )
    for old_name, new_name in legacy_column_pairs:
        if old_name in existing and new_name not in existing:
            conn.execute(
                f'ALTER TABLE "{TABLE_NAME}" RENAME COLUMN "{old_name}" TO "{new_name}"'
            )
            existing.remove(old_name)
            existing.add(new_name)
        elif old_name in existing and new_name in existing:
            conn.execute(
                f'UPDATE "{TABLE_NAME}" SET "{new_name}" = "{old_name}" '
                f'WHERE "{new_name}" IS NULL OR "{new_name}" = ?',
                ("",),
            )
            conn.execute(f'ALTER TABLE "{TABLE_NAME}" DROP COLUMN "{old_name}"')
            existing.remove(old_name)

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

