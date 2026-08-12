from dataclasses import dataclass
from familiar import Component, ComponentConfig


@dataclass
class Config(ComponentConfig):
    pass


class Listener(Component):
    def _setup(self):
        self.logger.info("Listener is setup")
        return

    def _do_work(self):
        self.logger.info("Listener is running and stuff...")

    def _teardown(self):
        self.logger.info("Listener is tearing down")
