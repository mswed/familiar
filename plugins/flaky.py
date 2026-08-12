import sys
import time
from dataclasses import dataclass
from multiprocessing.synchronize import Event
import signal
from familiar.logging_setup import configure_logging
from loguru import logger


@dataclass
class Config:
    fail_after: int = 5
    fail_mode: str = "raise"


class Flaky:
    @classmethod
    def as_process(cls, config: Config, stop_event: Event):
        # configure_logging()
        # Signal control belongs to the supervisor
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        p = cls(config, stop_event)
        p.start()

    def __init__(self, config, stop_event: Event) -> None:
        self.config = config
        self.stop_event = stop_event
        self.logger = logger.bind(component=self.__class__.__name__)

    def start(self):
        # Configuration of the listener happens here (resource registartion and setup etc)
        self._setup()
        try:
            self._run()
        finally:
            self._teardown()

    def _run(self):
        while not self.stop_event.is_set():
            self._do_work()
            self.stop_event.wait(timeout=5)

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
