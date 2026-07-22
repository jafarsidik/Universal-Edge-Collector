"""Task scheduler for plugin execution cycles."""

import logging
import threading
from collections.abc import Callable

logger = logging.getLogger(__name__)


class TaskScheduler:
    """Schedules and executes periodic tasks."""

    def __init__(self) -> None:
        self._tasks: list[threading.Timer] = []
        self._running = False

    def schedule_interval(
        self,
        func: Callable[[], None],
        interval: float,
        name: str = "unnamed",
    ) -> None:
        """Schedule a function to run at fixed intervals."""
        if not self._running:
            return

        def _wrapper() -> None:
            try:
                func()
            except Exception:
                logger.exception("Task '%s' failed", name)
            if self._running:
                timer = threading.Timer(interval, _wrapper)
                timer.daemon = True
                timer.start()
                self._tasks.append(timer)

        timer = threading.Timer(interval, _wrapper)
        timer.daemon = True
        timer.start()
        self._tasks.append(timer)
        logger.debug("Scheduled task '%s' every %.1fs", name, interval)

    def start(self) -> None:
        """Start the scheduler."""
        self._running = True
        logger.info("Task scheduler started")

    def stop(self) -> None:
        """Stop all scheduled tasks."""
        self._running = False
        for timer in self._tasks:
            timer.cancel()
        self._tasks.clear()
        logger.info("Task scheduler stopped")
