from dataclasses import dataclass
import socket
import time
from datetime import datetime, timezone
from shotgun_api3.shotgun import (
    Shotgun,
    AuthenticationFault,
    ProtocolError,
    ResponseError,
)
from familiar import Component, ComponentConfig, Database


@dataclass
class ListenerConfig(ComponentConfig):
    shotgrid_url: str = ""
    script_name: str = ""
    script_key: str = ""
    max_fetch_attempts: int = 5
    max_batch_size: int = 6000


class Listener(Component):
    Config = ListenerConfig

    def _setup(self):
        self.logger.info("Listener is setting up")
        self.max_fetch_attempts = self.config.max_fetch_attempts
        self.max_batch_size = self.config.max_batch_size

        self._sg = Shotgun(
            self.config.shotgrid_url, self.config.script_name, self.config.script_key
        )

        self._db = Database()
        self.last_processed_event = self._db.get_latest_event_id()

    def _do_work(self):
        self.logger.info("Listener is running and stuff...")
        events = self._get_new_events()
        if events:
            for e in events:
                self.logger.info(f"{e.get('event_type')} - {e.get('attribute_name')}")
                self._db.create_event(
                    e.get("id"),
                    e.get("event_type"),
                    e.get("attribute_name"),
                    e.get("created_at"),
                    datetime.now(timezone.utc).isoformat(),
                    payload=e,
                )

            self.last_processed_event = self._db.get_latest_event_id()

    def _get_new_events(self) -> list:
        self.logger.info(f"Fetching events starting with {self.last_processed_event}")
        filters = [["id", "greater_than", self.last_processed_event]]
        fields = [
            "id",
            "event_type",
            "attribute_name",
            "meta",
            "entity",
            "user",
            "project",
            "session_uuid",
            "created_at",
        ]
        order = [{"column": "id", "direction": "asc"}]

        fetch_count = 0
        while fetch_count <= self.max_fetch_attempts:
            try:
                events = self._sg.find(
                    "EventLogEntry", filters, fields, order, limit=self.max_batch_size
                )
                self.logger.info(f"Got {len(events)} events")
                return events
            except (
                AuthenticationFault,
                ProtocolError,
                ResponseError,
                socket.error,
            ) as e:
                self.logger.error(e)
                fetch_count += 1
                time.sleep(3)
                self.logger.info(f"try {fetch_count} out of {self.max_fetch_attempts}")
                if fetch_count == self.max_fetch_attempts:
                    raise RuntimeError("Listener failed to connect to SG")

        return []

    def _teardown(self):
        self.logger.info("Listener is tearing down")
        self._sg.close()
        self._db.close()
