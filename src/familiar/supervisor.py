import threading
import signal
from loguru import logger
from familiar.lifecycle import ComponentRecipe, ComponentStatus, ManagedComponent


class Supervisor:
    def __init__(self, recipes: list[ComponentRecipe]) -> None:
        # configure_logging()
        self.logger = logger.bind(component=self.__class__.__name__)
        self.stop_event = threading.Event()

        self.components: list[ManagedComponent] = []
        self._build_components_list(recipes)

    def _handle_stop(self, signum: int, frame: object):
        """Stop the loop when the user kills the process or the container shutsdown

        Parameters
        ----------
        signum : int
            The termination signal number
        frame : object
            The state of the program when it was interrupted
        """
        self.stop_event.set()

    def _stop_children(self):
        for c in self.components:
            self.logger.info(f"Waiting for {c.name} to shutdown")
            c.stop()

    def _build_components_list(self, recipes):
        for r in recipes:
            self.components.append(ManagedComponent(r))

    def run(self):
        # Setup signals
        signal.signal(signal.SIGINT, self._handle_stop)
        signal.signal(signal.SIGTERM, self._handle_stop)

        # Start up the components
        for c in self.components:
            c.start()

        # Our main event loop
        while not self.stop_event.is_set():
            self.logger.info("supervisor loop is running")
            for c in self.components:
                self.logger.info(f"Checking on process. {c.name} {c.is_alive}")
                if c.is_alive:
                    # Normal case, the process is a live, just process it
                    continue
                if c.status.is_dead:
                    # The process is stopped or failed, skip it
                    continue
                if c.should_restart:
                    self.logger.warning(
                        f"{c.name} needs to be restarted. Alive={c.is_alive} Status={c.status} Exitcode={c.exitcode} Retries={c.restart_count}"
                    )
                    c.restart()
                else:
                    # We should not restart the process. It either exited (cleanly or not) or we reached its max
                    # restart
                    self.logger.error(
                        f"{c.name} failed permanently. exitcode={c.exitcode} Retries={c.restart_count})"
                    )
                    if c.exitcode == 0:
                        self.logger.error(
                            f"{c.name} exited the loop without being asked. Check the plugin code!"
                        )
                    c.status = ComponentStatus.FAILED
                    # Check if it's a required component, if it is we shutdown the whole thing
                    if c.recipe.required:
                        self.logger.critical(
                            f"{c.name} failed to start and is a required component. The system will now shutdown."
                        )
                        self.stop_event.set()

            self.stop_event.wait(timeout=5)

        self.logger.info("Supervisor recieved a shutdown signal. Cleaning up.")
        self._stop_children()
        self.logger.info("Familiar has shutdown")
