import sqlite3
from pathlib import Path

DATABASE_NAME = "collector.db"


class Database:

    def __init__(self) -> None:
        self.db_path = Path(DATABASE_NAME)

    def connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def initialize(self) -> None:
        conn = self.connect()
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings(
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """)
        conn.commit()
        conn.close()
