from dataclasses import dataclass
import socket
import time
from datetime import datetime, timezone
from loguru import logger
from shotgun_api3.shotgun import (
    Shotgun,
    AuthenticationFault,
    ProtocolError,
    ResponseError,
)
from familiar import Component, ComponentConfig, Database
from pprint import pprint


@dataclass
class DispatcherConfig(ComponentConfig):
    shotgrid_url: str = ""
    script_name: str = ""
    script_key: str = ""
    max_fetch_attempts: int = 5
    max_batch_size: int = 6000


class Dispatcher(Component):
    Config = DispatcherConfig

    def _setup(self):
        self.logger.info("Dispatcher is setting up")
        self._db = Database()
        self.interest_map = self._db.get_all_interests()
        print("interests ---")
        pprint(self.interest_map)
        self.last_dispatched_event = self._db.get_latest_dispatch_id()

    def _do_work(self):
        self.logger.info("Dispatcher is running and stuff...")
        events = self._db.get_source_events(self.last_dispatched_event)
        if events:
            for e in events:
                for interest in self.interest_map:
                    if (
                        interest["event_type"] == e["event_type"]
                        and interest["attribute"] == e["attribute_name"]
                    ):
                        self._db.create_dispatch_record(
                            event_id=e["id"],
                            target_component=interest["Component"],
                            status="pending",
                        )

            self.last_processed_event = self._db.get_latest_dispatch_id()

    def _teardown(self):
        self.logger.info("Dispatcher is tearing down")
        self._db.close()

    def set_interest_map(self, interest_map):
        self.interest_map = interest_map
