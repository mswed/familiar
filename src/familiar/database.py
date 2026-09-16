import os
import sqlite3
import json
from pprint import pprint


class Database:
    def __init__(self, path=None) -> None:
        self.path = path or os.environ.get("FAMILIAR_DATABASE")
        if self.path is None:
            raise RuntimeError("Failed to connect to DB")

        self.conn = sqlite3.connect(self.path)
        # Set better concurrent read and write
        self.conn.execute("PRAGMA journal_mode=WAL")
        # Enforce foreign keys
        self.conn.execute("PRAGMA foreign_keys=ON")
        # Enable dict like access to data
        self.conn.row_factory = sqlite3.Row

        self.cursor = self.conn.cursor()
        self.create_tables()
        self.create_indexes()

    def create_tables(self):
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                    id           INTEGER PRIMARY KEY,
                    sg_event_id  INTEGER UNIQUE NOT NULL,
                    event_type   TEXT,
                    attribute_name TEXT,
                    created_at   TEXT,
                    received_at  TEXT,
                    payload      TEXT NOT NULL
                )

            """
        )
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS dispatch (
                    id           INTEGER PRIMARY KEY,
                    source_event INTEGER,
                    component TEXT, 
                    status TEXT, 
                    FOREIGN KEY (source_event) REFERENCES events(id)
                )
            """
        )

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS interests (
                    id           INTEGER PRIMARY KEY,
                    event_type TEXT,
                    component TEXT, 
                    attribute Text
                )
            """
        )

    def create_indexes(self):
        self.cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_events_type ON events(event_type)"
        )

    def create_event(
        self, sg_event_id, event_type, attribute_name, created_at, received_at, payload
    ):
        payload_json = json.dumps(payload, default=str)
        self.cursor.execute(
            "INSERT OR IGNORE INTO events (sg_event_id, event_type, attribute_name, created_at, received_at, payload) VALUES (?, ?, ?, ?, ?, ?)",
            (
                sg_event_id,
                event_type,
                attribute_name,
                created_at,
                received_at,
                payload_json,
            ),
        )
        self.conn.commit()

    def get_latest_event_id(self):
        self.cursor.execute("SELECT MAX(sg_event_id) FROM events")
        row = self.cursor.fetchone()
        return row[0] if row[0] is not None else 0

    def create_dispatch_record(self, event_id, target_component, status):
        self.cursor.execute(
            "INSERT OR IGNORE INTO dispatch (source_event, component, status) VALUES (?, ?, ?)",
            (event_id, target_component, status),
        )
        self.conn.commit()

    def get_latest_dispatch_id(self):
        self.cursor.execute("SELECT MAX(source_event) FROM dispatch")
        row = self.cursor.fetchone()
        return row[0] if row[0] is not None else 0

    def get_source_events(self, latest_id):
        self.cursor.execute(f"SELECT * FROM events WHERE id > {latest_id}")
        return self.cursor.fetchall()

    def create_interest(self, event_type, attribute, component):
        self.cursor.execute(
            "INSERT OR IGNORE INTO interests (event_type, attribute, component) VALUES (?, ?, ?)",
            (event_type, attribute, component),
        )
        self.conn.commit()

    def clear_all_interests(self):
        self.cursor.execute("DELETE FROM interests")

    def get_all_interests(self):
        self.cursor.execute("SELECT * FROM interests")
        return self.cursor.fetchall()

    def get_component_events(self, component):
        self.cursor.execute(
            f"SELECT * FROM dispatch WHERE component == {component} AND status == 'pending'"
        )
        return self.cursor.fetchall()

    def close(self):
        self.conn.close()
