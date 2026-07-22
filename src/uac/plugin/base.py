"""Abstract base class for all collector plugins."""

import logging
from abc import ABC, abstractmethod
from typing import Any

logger = logging.getLogger(__name__)


class BasePlugin(ABC):
    """Base class that all plugins must inherit from."""

    def __init__(self) -> None:
        self._configured = False
        self._enabled = True

    @property
    @abstractmethod
    def name(self) -> str:
        """Plugin name identifier."""

    @property
    @abstractmethod
    def vendor(self) -> str:
        """Vendor/device type this plugin supports."""

    @property
    @abstractmethod
    def category(self) -> str:
        """Plugin category (firewall, network, server, cloud)."""

    @property
    def version(self) -> str:
        """Plugin version."""
        return "0.1.0"

    @abstractmethod
    def configure(self, config: dict[str, Any]) -> None:
        """Configure the plugin with settings from cloud."""

    @abstractmethod
    def collect(self) -> list[dict[str, Any]]:
        """Collect telemetry data from the source.

        Returns:
            List of normalized telemetry events.
        """

    def start(self) -> None:
        """Called when plugin is started."""

    def stop(self) -> None:
        """Called when plugin is stopped."""

    def health_check(self) -> bool:
        """Check if plugin is healthy and can collect data."""
        return self._enabled

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} name={self.name!r} vendor={self.vendor!r}>"
