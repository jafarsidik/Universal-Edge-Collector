"""System resource collector - CPU, memory, disk, uptime."""

import logging
from typing import Any

from plugins.firewall.mikrotik.collectors.base import BaseCollector

logger = logging.getLogger(__name__)


class SystemCollector(BaseCollector):
    """Collects system resource data from MikroTik."""

    @property
    def collector_name(self) -> str:
        return "system"

    def collect(self, client: Any) -> list[dict[str, Any]]:
        events: list[dict[str, Any]] = []

        resource = self._collect_resource(client)
        if resource:
            events.append(resource)

        identity = self._collect_identity(client)
        if identity:
            events.append(identity)

        return events

    def _collect_resource(
        self, client: Any
    ) -> dict[str, Any] | None:
        try:
            results = client.command("/system resource print")
            if not results:
                return None
            r = results[0]
            return self._make_event(
                event_type="system_resource",
                data={
                    "cpu_count": self._safe_int(r.get("cpu-count", 0)),
                    "cpu_frequency": self._safe_int(
                        r.get("cpu-frequency", 0)
                    ),
                    "cpu_load": self._safe_int(r.get("cpu-load", 0)),
                    "total_memory": self._safe_int(
                        r.get("total-memory", 0)
                    ),
                    "free_memory": self._safe_int(
                        r.get("free-memory", 0)
                    ),
                    "total_hdd_space": self._safe_int(
                        r.get("total-hdd-space", 0)
                    ),
                    "free_hdd_space": self._safe_int(
                        r.get("free-hdd-space", 0)
                    ),
                    "uptime": r.get("uptime", ""),
                    "version": r.get("version", ""),
                    "build_time": r.get("build-time", ""),
                    "factory_software": r.get("factory-software", ""),
                    "architecture_name": r.get(
                        "architecture-name", ""
                    ),
                    "board_name": r.get("board-name", ""),
                },
                tags={"collector": "system"},
            )
        except Exception as e:
            logger.error("Failed to collect system resource: %s", e)
            return None

    def _collect_identity(
        self, client: Any
    ) -> dict[str, Any] | None:
        try:
            results = client.command("/system identity print")
            if not results:
                return None
            return self._make_event(
                event_type="system_identity",
                data={
                    "identity_name": results[0].get("name", ""),
                },
                tags={"collector": "system"},
            )
        except Exception as e:
            logger.error("Failed to collect identity: %s", e)
            return None
