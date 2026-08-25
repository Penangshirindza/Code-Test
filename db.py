import sqlite3
from pathlib import Path

DB_FILE = Path(__file__).parent / "data" / "fleet.db"


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS collections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            driver TEXT NOT NULL,
            truck_reg TEXT NOT NULL,
            tons_collected REAL NOT NULL,
            route TEXT NOT NULL,
            source_file TEXT,
            uploaded_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS recon_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            year INTEGER NOT NULL,
            month INTEGER NOT NULL,
            generated_at TEXT NOT NULL,
            generated_by TEXT NOT NULL,
            report_json TEXT NOT NULL,
            UNIQUE(year, month)
        );
        """
    )
    conn.commit()
    conn.close()
