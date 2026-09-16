from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Callable
from multiprocessing import Event, Process
from loguru import logger


@dataclass
class ComponentRecipe:
    name: str
    target: Callable
    config: dict = field(default_factory=dict)
    handles: list = field(default_factory=list)
    required: bool = False


class ComponentStatus(Enum):
    RUNNING = auto()
    STOPPED = auto()
    FAILED = auto()

    @property
    def is_dead(self):
        return self in [ComponentStatus.STOPPED, ComponentStatus.FAILED]


class ManagedComponent:
    MAX_RESTARTS = 5

    def __init__(self, recipe: ComponentRecipe) -> None:
        self.logger = logger
        self.recipe = recipe
        self.process = None
        self.stop_event = None
        self.status = ComponentStatus.STOPPED
        # Basic restart_count for now. At some point we need to be able to reset this
        # once the process has been running long enough
        self.restart_count = 0

    @property
    def is_alive(self):
        return self.process is not None and self.process.is_alive()

    @property
    def exitcode(self):
        return self.process.exitcode if self.process else None

    @property
    def name(self):
        return self.recipe.name

    @property
    def should_restart(self):
        if self.status.is_dead:
            # We do not restart stopped or failed processes
            return False
        if self.is_alive:
            # A live process does not need to be restarted
            return False
        if self.exitcode == 0:
            # A familiar plugin should never exit the loop unless
            # asked to do so by the supervisor. We don't need to restart it
            # but we do need to report a bug in the plugin
            return False
        if self.restart_count >= self.MAX_RESTARTS:
            # We have tried restarting enough times. Give up.
            return False

        return True

    def start(self):
        self.stop_event = Event()
        self.process = Process(
            target=self.recipe.target, args=(self.recipe.config, self.stop_event)
        )
        self.process.start()
        self.status = ComponentStatus.RUNNING

    def stop(self):
        if self.stop_event is None or self.process is None:
            # Te process was never properly started
            return

        # Set the stop event to the process gets the signal to stop
        self.stop_event.set()

        # Wait for the process to shutdown
        self.process.join(timeout=10)
        if self.process.is_alive():
            self.logger.warning(f"{self.name} failed to stop. Force quitting")
            # The process failed to stop gracefully, force it
            self.process.terminate()
            self.process.join()

        self.status = ComponentStatus.STOPPED

    def restart(self):
        self.stop()
        self.start()
        self.restart_count += 1
        print(f"RESTARTED {self.restart_count} out of {self.MAX_RESTARTS}")
