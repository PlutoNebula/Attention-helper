from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

from sqlalchemy import MetaData, Table, create_engine, text


TABLE_ORDER = [
    "users",
    "attention_records",
    "tasks",
    "subtasks",
    "suggestions",
    "pomodoro_records",
    "pomodoro_settings",
    "notifications",
]


def fetch_rows(sqlite_path: Path, table_name: str) -> list[dict]:
    connection = sqlite3.connect(sqlite_path)
    connection.row_factory = sqlite3.Row
    try:
        rows = connection.execute(f"SELECT * FROM {table_name}").fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def reset_mysql_tables(mysql_engine, metadata: MetaData) -> None:
    with mysql_engine.begin() as connection:
        connection.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for table_name in reversed(TABLE_ORDER):
            table = Table(table_name, metadata, autoload_with=mysql_engine)
            connection.execute(table.delete())
        connection.execute(text("SET FOREIGN_KEY_CHECKS = 1"))


def import_table(mysql_engine, metadata: MetaData, table_name: str, rows: list[dict]) -> None:
    if not rows:
        return

    table = Table(table_name, metadata, autoload_with=mysql_engine)
    with mysql_engine.begin() as connection:
        connection.execute(table.insert(), rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Migrate local SQLite data into a MySQL database.")
    parser.add_argument(
        "--sqlite-path",
        default="test.db",
        help="Path to the source SQLite database, relative to backend/ if not absolute.",
    )
    parser.add_argument(
        "--mysql-url",
        required=True,
        help="SQLAlchemy MySQL URL.",
    )
    parser.add_argument(
        "--skip-reset",
        action="store_true",
        help="Do not clear MySQL tables before importing data.",
    )
    args = parser.parse_args()

    backend_dir = Path(__file__).resolve().parents[1]
    sqlite_path = Path(args.sqlite_path)
    if not sqlite_path.is_absolute():
        sqlite_path = backend_dir / sqlite_path
    sqlite_path = sqlite_path.resolve()

    if not sqlite_path.exists():
        raise FileNotFoundError(f"SQLite database not found: {sqlite_path}")

    mysql_engine = create_engine(args.mysql_url, pool_pre_ping=True)
    metadata = MetaData()

    if not args.skip_reset:
        reset_mysql_tables(mysql_engine, metadata)

    for table_name in TABLE_ORDER:
        rows = fetch_rows(sqlite_path, table_name)
        import_table(mysql_engine, metadata, table_name, rows)
        print(f"{table_name}: imported {len(rows)} rows")


if __name__ == "__main__":
    main()
