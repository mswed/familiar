from dataclasses import dataclass
from shotgun_api3 import shotgun
from familiar import Component, ComponentConfig


@dataclass
class Config(ComponentConfig):
    shotgrid_url: str = "https://www.beapot.com"
    script_name: str = "bob the builder"
    script_key: str = "fdsfsaflkajfalkfja"
    max_fetch_attempts = 5
    max_batch_size = 50


class Listener(Component):
    def _setup(self):
        self.logger.info("Listener is setting up")
        self.max_fetch_attempts = self.config.max_fetch_attempts
        self.max_batch_size = self.config.max_batch_size

        self._sg = shotgun.Shotgun(
            self.config.shotgrid_url, self.config.script_name, self.config.script_key
        )

        self.last_processed_event = 1

    def _do_work(self):

        self.logger.info("Listener is running and stuff...")
        events = self._get_new_events()

    def _get_new_events(self):
        filters = [["id", "greater_than", self.last_processed_event - 1]]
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
            events = self._sg.find(
                "EventLogEntry", filters, fields, order, limit=self.max_batch_size
            )

            return events

    def _teardown(self):
        self.logger.info("Listener is tearing down")
        self._sg.close()
