from dataclasses import dataclass
from multiprocessing.synchronize import Event
import signal
from familiar.logging_setup import configure_logging
from loguru import logger


@dataclass
class Config:
    pass


class Listener:
    @classmethod
    def as_process(cls, config, stop_event: Event):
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
        self.logger.info("Listener is setup")
        return

    def _do_work(self):
        self.logger.info("Listener is running and stuff...")

    def _teardown(self):
        self.logger.info("Listener is tearing down")
