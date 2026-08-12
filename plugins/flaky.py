import sys
import time
from dataclasses import dataclass
from familiar import Component, ComponentConfig


@dataclass
class Config(ComponentConfig):
    fail_after: int = 5
    fail_mode: str = "raise"


class Flaky(Component):
    def _setup(self):
        self.fail_after = self.config.fail_after
        self.fail_mode = self.config.fail_mode
        if self.fail_mode == "setup":
            raise RuntimeError("Oh no! Flaky crashed during startup!")

        self.retry_count = 0
        self.logger.info("Flaky is setup")

    def _do_work(self):
        if self.retry_count >= self.fail_after:
            if self.fail_mode == "raise":
                raise RuntimeError("Oh no! Flaky crashed!")
            if self.fail_mode == "clean":
                sys.exit(0)
            if self.fail_mode == "hang":
                while True:
                    time.sleep(1)
        self.retry_count += 1
        self.logger.info(f"Flaky is running ({self.retry_count})...")

    def _teardown(self):
        self.logger.info("Flaky is tearing down")
