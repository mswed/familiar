from abc import ABC, abstractmethod
from dataclasses import dataclass
from multiprocessing.synchronize import Event
import signal
from typing import Optional
from loguru import logger


@dataclass
class ComponentConfig:
    poll_interval: int = 5


@dataclass(frozen=True)
class ComponentInterest:
    """A hashable, immutable class to hold what the Component is interested in

    Attributes
    ----------
    event_type : Type of event we're interested in
    attribute_name : Optional SG field name we're interested in

    """

    event_type: str
    attribute_name: Optional[str] = None

    def matches(self, event_type: str, attribute_name: Optional[str]) -> bool:
        if self.event_type != event_type:
            # The component does not care about this event
            return False
        if self.attribute_name is None:
            # The component is interested in the event and ALL attribute names
            return True

        # Check if we're interested in the attribute
        return self.attribute_name == attribute_name


class Component(ABC):
    Config: type[ComponentConfig] = ComponentConfig
    handles: list[ComponentInterest]

    @classmethod
    def as_process(cls, config: ComponentConfig, stop_event: Event):
        """Create a component as a process so the supervisor can manage it

        Parameters
        ----------
        config : Config
            The component's configuration
        stop_event : Event
            The event the supervisor sets to stop the process (created by ManagedComponent)
        """
        # Signal control belongs to the supervisor
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        p = cls(config, stop_event)
        p.start()

    def __init__(self, config: ComponentConfig, stop_event: Event) -> None:
        """Initialize a component

        Parameters
        ----------
        config : Config
            The component's configuration class
        stop_event : Event
            The event the supervisor sets to stop the process (created by ManagedComponent)

        """
        self.config = config
        self.stop_event = stop_event
        self.logger = logger.bind(component=self.__class__.__name__)

    def start(self):
        """Start the component"""
        self._setup()
        try:
            self._run()
        finally:
            self._teardown()

    def _run(self):
        """The main event loop"""
        while not self.stop_event.is_set():
            self._do_work()
            # TODO: Time out probably belongs in the config
            self.stop_event.wait(timeout=self.config.poll_interval)

    def _setup(self):
        """
        The component setup. Called by start. This is where we process the config
        into the class and set attributes we would normally set in __init__
        """
        pass

    @abstractmethod
    def _do_work(self):
        """
        The main logic of the component. This is what the component will do while looping
        """
        pass

    def _teardown(self):
        """
        The logic that runs once the component is shutting down
        """
        pass
