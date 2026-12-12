import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).parent / "power_window.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    return connection


def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            device_type TEXT NOT NULL,
            state TEXT NOT NULL,
            priority TEXT NOT NULL,
            charge_percent INTEGER,
            capacity INTEGER,
            cycle_duration INTEGER,
            power_or_btu INTEGER,
            output_power INTEGER
        )
    """)

    connection.commit()
    connection.close()
