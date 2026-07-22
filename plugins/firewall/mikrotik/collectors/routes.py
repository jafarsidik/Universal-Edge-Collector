"""Routes collector - routing table, gateway status."""

import logging
from typing import Any

from plugins.firewall.mikrotik.collectors.base import BaseCollector

logger = logging.getLogger(__name__)


class RoutesCollector(BaseCollector):
    """Collects routing table from MikroTik."""

    @property
    def collector_name(self) -> str:
        return "routes"

    def collect(self, client: Any) -> list[dict[str, Any]]:
        try:
            routes = client.command("/ip route print detail")
        except Exception as e:
            logger.error("Failed to collect routes: %s", e)
            return []

        events: list[dict[str, Any]] = []
        for route in routes:
            dst = route.get("dst-address", "")
            if not dst or dst == "0.0.0.0/0":
                is_default = dst == "0.0.0.0/0"
            else:
                is_default = False

            event = self._make_event(
                event_type="route",
                data={
                    "dst_address": dst,
                    "gateway": route.get("gateway", ""),
                    "distance": self._safe_int(
                        route.get("distance", 0)
                    ),
                    "scope": self._safe_int(
                        route.get("scope", 0)
                    ),
                    "target_scope": self._safe_int(
                        route.get("target-scope", 0)
                    ),
                    "type": route.get("type", ""),
                    "is_active": route.get("active", "false"),
                    "is_static": route.get("static", "false"),
                    "is_default": is_default,
                    "routing_mark": route.get("routing-mark", ""),
                    "comment": route.get("comment", ""),
                },
                tags={
                    "collector": "routes",
                    "is_default": str(is_default),
                },
            )
            events.append(event)

        logger.debug("Collected %d route events", len(events))
        return events
