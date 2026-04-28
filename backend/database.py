import sqlite3
from contextlib import contextmanager
from typing import Iterator

from backend.config import settings


def dict_factory(cursor: sqlite3.Cursor, row: tuple) -> dict:
    return {column[0]: row[index] for index, column in enumerate(cursor.description)}


@contextmanager
def db() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(settings.db_path)
    connection.row_factory = dict_factory
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def init_db() -> None:
    with db() as connection:
        existing_columns = connection.execute("PRAGMA table_info(citizens)").fetchall()
        if existing_columns and "latitude" not in {column["name"] for column in existing_columns}:
            connection.execute("DROP TABLE citizens")

        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS citizens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL UNIQUE,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL
            );

            CREATE TABLE IF NOT EXISTS facilities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                pincode TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS disasters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                pincode TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                disaster_id INTEGER,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                message TEXT NOT NULL,
                provider_status TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                phone TEXT NOT NULL,
                latitude REAL,
                longitude REAL,
                status TEXT NOT NULL,
                action TEXT NOT NULL,
                response TEXT NOT NULL,
                priority INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS agent_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_key TEXT NOT NULL UNIQUE,
                disaster_type TEXT NOT NULL,
                reason TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                radius_km REAL NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                summary TEXT NOT NULL,
                details TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS government_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alert_id TEXT UNIQUE,
                title TEXT NOT NULL,
                description TEXT,
                disaster_type TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS missing_persons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_name TEXT,
                age TEXT,
                location_found TEXT NOT NULL,
                description TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )


def seed_demo_data() -> None:
    citizens = [
        ("Mohammed Akmal", "+918978517039", 12.9716, 77.5946),
        ("Kashif", "+919381664142", 12.9719, 77.6412),
        ("Hafeez", "+917569050294", 12.9352, 77.6245),
        ("Abdullah", "+919959182276", 28.6139, 77.2090),
        ("Wasay", "+918019573667", 18.9388, 72.8354),
    ]
    facilities = [
        ("Victoria Hospital", "hospital", 12.9652, 77.5869, "560001"),
        ("Indiranagar Emergency Clinic", "hospital", 12.9784, 77.6408, "560008"),
        ("Koramangala Relief Shelter", "shelter", 12.9352, 77.6245, "560034"),
        ("Central Delhi Relief Camp", "shelter", 28.6139, 77.209, "110001"),
    ]

    with db() as connection:
        for citizen in citizens:
            connection.execute(
                "INSERT OR IGNORE INTO citizens (name, phone, latitude, longitude) VALUES (?, ?, ?, ?)",
                citizen,
            )
        for facility in facilities:
            connection.execute(
                """
                INSERT INTO facilities (name, type, latitude, longitude, pincode)
                SELECT ?, ?, ?, ?, ?
                WHERE NOT EXISTS (SELECT 1 FROM facilities WHERE name = ?)
                """,
                (*facility, facility[0]),
            )
