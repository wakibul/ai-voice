import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "voicebot.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                lead_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                property_interest TEXT NOT NULL,
                budget INTEGER,
                status TEXT NOT NULL DEFAULT 'new'
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS calls (
                call_id TEXT PRIMARY KEY,
                lead_id TEXT NOT NULL,
                customer_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                result TEXT NOT NULL,
                FOREIGN KEY (lead_id) REFERENCES leads(lead_id)
            )
        """)
        count = connection.execute("SELECT COUNT(*) FROM leads").fetchone()[0]
        if count == 0:
            connection.executemany("""
                INSERT INTO leads (lead_id, name, phone, property_interest, budget, status)
                VALUES (?, ?, ?, ?, ?, ?)
            """, [
                ("LEAD001", "Alex Morgan", "+15550001001", "2-bedroom apartment", 250000, "new"),
                ("LEAD002", "Jamie Taylor", "+15550001002", "3-bedroom apartment", 350000, "new"),
                ("LEAD003", "Riley Jordan", "+15550001003", "Townhouse", 400000, "new"),
            ])
