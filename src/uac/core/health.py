"""Health check module for collector status monitoring."""

import logging
import platform
import time
from dataclasses import dataclass, field

from uac.version import __version__

logger = logging.getLogger(__name__)


@dataclass
class HealthStatus:
    """Represents the health status of the collector."""

    version: str = __version__
    hostname: str = field(default_factory=platform.node)
    platform: str = field(default_factory=platform.platform)
    uptime: float = 0.0
    plugins_loaded: int = 0
    plugins_active: int = 0
    events_collected: int = 0
    events_sent: int = 0
    events_failed: int = 0
    last_heartbeat: float = 0.0
    status: str = "starting"


class HealthChecker:
    """Monitors collector health and provides status."""

    def __init__(self) -> None:
        self._start_time = time.time()
        self.status = HealthStatus()

    def get_status(self) -> HealthStatus:
        """Get current health status."""
        self.status.uptime = time.time() - self._start_time
        return self.status

    def is_healthy(self) -> bool:
        """Check if collector is healthy."""
        return self.status.status == "running"

    def mark_running(self) -> None:
        """Mark collector as running."""
        self.status.status = "running"
        logger.info("Health status: running")

    def mark_stopping(self) -> None:
        """Mark collector as stopping."""
        self.status.status = "stopping"

    def mark_stopped(self) -> None:
        """Mark collector as stopped."""
        self.status.status = "stopped"

    def increment_events_collected(self, count: int = 1) -> None:
        """Increment collected events counter."""
        self.status.events_collected += count

    def increment_events_sent(self, count: int = 1) -> None:
        """Increment sent events counter."""
        self.status.events_sent += count

    def increment_events_failed(self, count: int = 1) -> None:
        """Increment failed events counter."""
        self.status.events_failed += count
