"""Wireless collector - clients, signal strength, frequency."""

import logging
from typing import Any

from plugins.firewall.mikrotik.collectors.base import BaseCollector

logger = logging.getLogger(__name__)


class WirelessCollector(BaseCollector):
    """Collects wireless interface data from MikroTik."""

    @property
    def collector_name(self) -> str:
        return "wireless"

    def collect(self, client: Any) -> list[dict[str, Any]]:
        events: list[dict[str, Any]] = []
        events.extend(self._collect_interfaces(client))
        events.extend(self._collect_registration(client))
        return events

    def _collect_interfaces(
        self, client: Any
    ) -> list[dict[str, Any]]:
        try:
            ifaces = client.command(
                "/interface wireless print detail"
            )
        except Exception as e:
            logger.error(
                "Failed to collect wireless interfaces: %s", e
            )
            return []

        events: list[dict[str, Any]] = []
        for iface in ifaces:
            event = self._make_event(
                event_type="wireless_interface",
                data={
                    "interface": iface.get("name", ""),
                    "ssid": iface.get("ssid", ""),
                    "frequency": self._safe_int(
                        iface.get("frequency", 0)
                    ),
                    "band": iface.get("band", ""),
                    "channel_width": iface.get(
                        "channel-width", ""
                    ),
                    "mode": iface.get("mode", ""),
                    "status": iface.get("status", ""),
                    "client_count": self._safe_int(
                        iface.get("client-count", 0)
                    ),
                    "noise_floor": self._safe_int(
                        iface.get("noise-floor", 0)
                    ),
                    " tx_rate": iface.get("tx-rate", ""),
                    "rx_rate": iface.get("rx-rate", ""),
                },
                tags={
                    "collector": "wireless",
                    "interface": iface.get("name", ""),
                },
            )
            events.append(event)

        return events

    def _collect_registration(
        self, client: Any
    ) -> list[dict[str, Any]]:
        try:
            clients = client.command(
                "/interface wireless registration-table print detail"
            )
        except Exception as e:
            logger.error(
                "Failed to collect wireless clients: %s", e
            )
            return []

        events: list[dict[str, Any]] = []
        for client_entry in clients:
            event = self._make_event(
                event_type="wireless_client",
                data={
                    "interface": client_entry.get("interface", ""),
                    "mac_address": client_entry.get(
                        "mac-address", ""
                    ),
                    "signal_strength": self._safe_int(
                        client_entry.get("signal-strength", 0)
                    ),
                    "signal_to_noise": self._safe_int(
                        client_entry.get("signal-to-noise", 0)
                    ),
                    "tx_rate": client_entry.get("tx-rate", ""),
                    "rx_rate": client_entry.get("rx-rate", ""),
                    "uptime": client_entry.get("uptime", ""),
                    "last_activity": client_entry.get(
                        "last-activity", ""
                    ),
                },
                tags={
                    "collector": "wireless",
                    "mac_address": client_entry.get(
                        "mac-address", ""
                    ),
                },
            )
            events.append(event)

        return events
