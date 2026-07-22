"""FortiGate plugin - collects telemetry from FortiGate firewalls via API."""

import logging
from typing import Any

from uac.plugin.base import BasePlugin

logger = logging.getLogger(__name__)


class Plugin(BasePlugin):
    """FortiGate firewall telemetry collector."""

    @property
    def name(self) -> str:
        return "fortigate"

    @property
    def vendor(self) -> str:
        return "fortinet"

    @property
    def category(self) -> str:
        return "firewall"

    @property
    def version(self) -> str:
        return "0.1.0"

    def __init__(self) -> None:
        super().__init__()
        self._host: str = ""
        self._token: str = ""
        self._api_url: str = ""

    def configure(self, config: dict[str, Any]) -> None:
        """Configure FortiGate connection."""
        self._host = config.get("host", "")
        self._token = config.get("token", "")
        self._api_url = f"https://{self._host}/api/v2"
        self._configured = True
        logger.info("FortiGate plugin configured for %s", self._host)

    def collect(self) -> list[dict[str, Any]]:
        """Collect telemetry from FortiGate."""
        events: list[dict[str, Any]] = []

        events.extend(self._collect_traffic_logs())
        events.extend(self._collect_system_status())
        events.extend(self._collect_vpn_status())

        return events

    def _collect_traffic_logs(self) -> list[dict[str, Any]]:
        """Collect traffic log entries."""
        # TODO: Implement FortiGate API call
        # GET /api/v2/log/traffic/filter?limit=100
        return []

    def _collect_system_status(self) -> list[dict[str, Any]]:
        """Collect system status information."""
        # TODO: Implement FortiGate API call
        # GET /api/v2/monitor/system/status
        return []

    def _collect_vpn_status(self) -> list[dict[str, Any]]:
        """Collect VPN tunnel status."""
        # TODO: Implement FortiGate API call
        # GET /api/v2/monitor/vpn/ipsec
        return []
