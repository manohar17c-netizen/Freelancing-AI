"""Copy a local SQLite snapshot into an empty PostgreSQL database.

Run with DATABASE_URL set to the destination. Sessions and temporary counters
are intentionally excluded. The source is opened read-only.
"""
import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

from database import DATABASE_URL, connect
from server import SCHEMA, SCHEMA_CORE

TABLES = (
    "users", "user_roles", "jobs", "role_briefs", "applications",
    "application_reports", "ai_reviews", "records", "performance_checkins",
)


def migrate(source):
    if not DATABASE_URL:
        raise ValueError("Set DATABASE_URL to the destination PostgreSQL database.")
    uri = Path(source).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as old:
        old.row_factory = sqlite3.Row
        existing = {r[0] for r in old.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        with connect() as target:
            target.initialize(SCHEMA + SCHEMA_CORE)
            for table in TABLES:
                if target.execute(f"SELECT count(*) FROM {table}").fetchone()[0]:
                    raise ValueError("Destination must be empty. No records were copied.")
            counts = {}
            for table in TABLES:
                if table not in existing:
                    continue
                rows = old.execute(f"SELECT * FROM {table}")
                columns = [column[0] for column in rows.description]
                placeholders = ",".join("?" for _ in columns)
                names = ",".join('"' + name.replace('"', '""') + '"' for name in columns)
                count = 0
                for row in rows:
                    target.execute(f"INSERT INTO {table} ({names}) VALUES ({placeholders})", tuple(row))
                    count += 1
                counts[table] = count
            for table in ("jobs", "applications", "records"):
                maximum = target.execute(f"SELECT max(id) FROM {table}").fetchone()[0]
                if maximum is not None:
                    target.execute("SELECT setval(pg_get_serial_sequence(?, 'id'), ?, true)", (table, maximum))
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="Path to a consistent SQLite backup")
    args = parser.parse_args()
    for table, count in migrate(args.source).items():
        print(f"{table}: {count}")
