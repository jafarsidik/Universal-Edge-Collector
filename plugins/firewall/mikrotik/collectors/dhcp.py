"""DHCP leases collector - active leases, MAC, IP."""

import logging
from typing import Any

from plugins.firewall.mikrotik.collectors.base import BaseCollector

logger = logging.getLogger(__name__)


class DHCPLeasesCollector(BaseCollector):
    """Collects DHCP lease information from MikroTik."""

    @property
    def collector_name(self) -> str:
        return "dhcp"

    def collect(self, client: Any) -> list[dict[str, Any]]:
        try:
            leases = client.command(
                "/ip dhcp-server lease print detail"
            )
        except Exception as e:
            logger.error("Failed to collect DHCP leases: %s", e)
            return []

        events: list[dict[str, Any]] = []
        for lease in leases:
            event = self._make_event(
                event_type="dhcp_lease",
                data={
                    "address": lease.get("address", ""),
                    "mac_address": lease.get("mac-address", ""),
                    "hostname": lease.get("host-name", ""),
                    "status": lease.get("status", ""),
                    "server": lease.get("server", ""),
                    "active_address": lease.get(
                        "active-address", ""
                    ),
                    "active_mac_address": lease.get(
                        "active-mac-address", ""
                    ),
                    "expires": lease.get("expires", ""),
                    "dynamic": lease.get("dynamic", "false"),
                },
                tags={
                    "collector": "dhcp",
                    "mac_address": lease.get("mac-address", ""),
                },
            )
            events.append(event)

        logger.debug("Collected %d DHCP lease events", len(events))
        return events
