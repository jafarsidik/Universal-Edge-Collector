"""Interface traffic collector - rx/tx bytes, packets, errors."""

import logging
from typing import Any

from plugins.firewall.mikrotik.collectors.base import BaseCollector

logger = logging.getLogger(__name__)


class InterfaceCollector(BaseCollector):
    """Collects interface statistics from MikroTik."""

    @property
    def collector_name(self) -> str:
        return "interface"

    def collect(self, client: Any) -> list[dict[str, Any]]:
        try:
            interfaces = client.command("/interface print detail")
        except Exception as e:
            logger.error("Failed to collect interfaces: %s", e)
            return []

        events: list[dict[str, Any]] = []
        for iface in interfaces:
            name = iface.get("name", "")
            if not name or name in ("lo", "wireless"):
                continue

            event = self._make_event(
                event_type="interface",
                data={
                    "interface": name,
                    "type": iface.get("type", ""),
                    "status": iface.get("status", "unknown"),
                    "mac_address": iface.get("mac-address", ""),
                    "actual_mtu": self._safe_int(
                        iface.get("actual-mtu", 0)
                    ),
                    "rx_bytes": self._safe_int(
                        iface.get("rx-byte", 0)
                    ),
                    "tx_bytes": self._safe_int(
                        iface.get("tx-byte", 0)
                    ),
                    "rx_packets": self._safe_int(
                        iface.get("rx-packet", 0)
                    ),
                    "tx_packets": self._safe_int(
                        iface.get("tx-packet", 0)
                    ),
                    "rx_errors": self._safe_int(
                        iface.get("rx-error", 0)
                    ),
                    "tx_errors": self._safe_int(
                        iface.get("tx-error", 0)
                    ),
                    "rx_drops": self._safe_int(
                        iface.get("rx-drop", 0)
                    ),
                    "tx_drops": self._safe_int(
                        iface.get("tx-drop", 0)
                    ),
                    "link_downs": self._safe_int(
                        iface.get("link-downs", 0)
                    ),
                },
                tags={"interface": name, "collector": "interface"},
            )
            events.append(event)

        logger.debug("Collected %d interface events", len(events))
        return events
