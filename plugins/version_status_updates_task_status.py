import sys
import time
from dataclasses import dataclass
from familiar import Component, ComponentConfig, ComponentInterest
from familiar.database import Database


@dataclass
class Config(ComponentConfig):
    fail_after: int = 5
    fail_mode: str = "raise"


class VersionStatusToTaskStatus(Component):
    handles = [
        ComponentInterest(
            event_type="Shotgun_Version_Change", attribute_name="sg_status_list"
        )
    ]

    def _setup(self):
        self._db = Database()
        self.logger.info("Version status monitor is setup")

    def _do_work(self):
        self.logger.info("Version status monitor is running and stuff...")

    def _teardown(self):
        self.logger.info("Version status monitor is tearing down")
