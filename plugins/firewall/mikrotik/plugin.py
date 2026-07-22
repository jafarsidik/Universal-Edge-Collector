"""MikroTik plugin - collects telemetry from MikroTik routers."""

import logging
from typing import Any

from plugins.firewall.mikrotik.client import MikroTikClient
from plugins.firewall.mikrotik.collectors.base import BaseCollector
from plugins.firewall.mikrotik.collectors.dhcp import (
    DHCPLeasesCollector,
)
from plugins.firewall.mikrotik.collectors.firewall import (
    FirewallCollector,
)
from plugins.firewall.mikrotik.collectors.health import HealthCollector
from plugins.firewall.mikrotik.collectors.interface import (
    InterfaceCollector,
)
from plugins.firewall.mikrotik.collectors.routes import RoutesCollector
from plugins.firewall.mikrotik.collectors.system import SystemCollector
from plugins.firewall.mikrotik.collectors.traffic import (
    TrafficCollector,
)
from plugins.firewall.mikrotik.collectors.wireless import (
    WirelessCollector,
)
from uac.plugin.base import BasePlugin

logger = logging.getLogger(__name__)

COLLECTOR_MAP: dict[str, type[BaseCollector]] = {
    "interface": InterfaceCollector,
    "system": SystemCollector,
    "health": HealthCollector,
    "dhcp": DHCPLeasesCollector,
    "firewall": FirewallCollector,
    "routes": RoutesCollector,
    "wireless": WirelessCollector,
    "traffic": TrafficCollector,
}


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
        self._device_id: str = ""
        self._client: MikroTikClient | None = None
        self._collectors: list[BaseCollector] = []

    def configure(self, config: dict[str, Any]) -> None:
        self._host = config.get("host", "")
        self._device_id = config.get("device_id", "")
        username = config.get("username", "")
        password = config.get("password", "")
        protocol = config.get("protocol", "api")
        port = config.get("port")
        enabled = config.get(
            "enabled_collectors",
            list(COLLECTOR_MAP.keys()),
        )

        self._client = MikroTikClient(
            host=self._host,
            username=username,
            password=password,
            protocol=protocol,
            port=port,
        )

        self._collectors = []
        for name in enabled:
            cls = COLLECTOR_MAP.get(name)
            if cls:
                self._collectors.append(
                    cls(
                        device_id=self._device_id,
                        host=self._host,
                    )
                )

        self._configured = True
        logger.info(
            "MikroTik plugin configured for %s "
            "(%d collectors: %s)",
            self._host,
            len(self._collectors),
            ", ".join(c.collector_name for c in self._collectors),
        )

    def start(self) -> None:
        if self._client:
            connected = self._client.connect()
            if not connected:
                logger.error(
                    "Failed to connect to MikroTik at %s",
                    self._host,
                )

    def stop(self) -> None:
        if self._client:
            self._client.close()

    def collect(self) -> list[dict[str, Any]]:
        if not self._client or not self._client.is_connected:
            logger.warning(
                "MikroTik not connected, skipping collection"
            )
            return []

        events: list[dict[str, Any]] = []
        for collector in self._collectors:
            try:
                result = collector.collect(self._client)
                events.extend(result)
            except Exception as e:
                logger.error(
                    "Collector %s failed: %s",
                    collector.collector_name,
                    e,
                )

        return events

    def health_check(self) -> bool:
        if self._client:
            return self._client.is_connected
        return False
