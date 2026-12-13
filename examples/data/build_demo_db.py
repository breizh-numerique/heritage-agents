"""Create a small SQLite database of fictional deeds for demonstrations."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path


def build(path: Path) -> None:
    """Rebuild the demo tables from the fictional deeds stored alongside this file."""
    with Path(__file__).with_name("deeds.json").open(encoding="utf-8") as file:
        deeds = json.load(file)

    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute("BEGIN")
        connection.execute("DROP TABLE IF EXISTS deeds_fts")
        connection.execute("DROP TABLE IF EXISTS deeds")
        connection.execute(
            """
            CREATE TABLE deeds (
                id INTEGER PRIMARY KEY,
                year INTEGER,
                kind TEXT,
                parish TEXT,
                place TEXT,
                parties TEXT,
                text TEXT
            )
            """
        )
        connection.execute(
            """
            CREATE VIRTUAL TABLE deeds_fts USING fts5(
                text, parties, place, content='deeds', content_rowid='id'
            )
            """
        )
        connection.executemany(
            """
            INSERT INTO deeds (year, kind, parish, place, parties, text)
            VALUES (:year, :kind, :parish, :place, :parties, :text)
            """,
            deeds,
        )
        connection.execute("INSERT INTO deeds_fts(deeds_fts) VALUES('rebuild')")


if __name__ == "__main__":
    default_path = Path(__file__).with_name("demo.db")
    build(default_path)
