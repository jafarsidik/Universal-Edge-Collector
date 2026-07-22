"""MikroTik plugin - collects telemetry from MikroTik routers via API."""

import logging
from typing import Any

from uac.plugin.base import BasePlugin

logger = logging.getLogger(__name__)


class Plugin(BasePlugin):
    """MikroTik router telemetry collector."""

    @property
    def name(self) -> str:
        return "mikrotik"

    @property
    def vendor(self) -> str:
        return "mikrotik"

    @property
    def category(self) -> str:
        return "firewall"

    @property
    def version(self) -> str:
        return "0.1.0"

    def __init__(self) -> None:
        super().__init__()
        self._host: str = ""
        self._username: str = ""
        self._password: str = ""

    def configure(self, config: dict[str, Any]) -> None:
        """Configure MikroTik connection."""
        self._host = config.get("host", "")
        self._username = config.get("username", "")
        self._password = config.get("password", "")
        self._configured = True
        logger.info("MikroTik plugin configured for %s", self._host)

    def collect(self) -> list[dict[str, Any]]:
        """Collect telemetry from MikroTik."""
        events: list[dict[str, Any]] = []
        # TODO: Implement MikroTik API calls
        return events
