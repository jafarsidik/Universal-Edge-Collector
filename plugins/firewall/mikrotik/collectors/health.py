"""Health collector - voltage, temperature, fan speed."""

import logging
from typing import Any

from plugins.firewall.mikrotik.collectors.base import BaseCollector

logger = logging.getLogger(__name__)


class HealthCollector(BaseCollector):
    """Collects health data from MikroTik."""

    @property
    def collector_name(self) -> str:
        return "health"

    def collect(self, client: Any) -> list[dict[str, Any]]:
        try:
            results = client.command("/system health print")
        except Exception as e:
            logger.error("Failed to collect health: %s", e)
            return []

        if not results:
            return []

        events: list[dict[str, Any]] = []
        for entry in results:
            data: dict[str, Any] = {}

            if "voltage" in entry:
                data["voltage"] = self._safe_float(entry["voltage"])
            if "temperature" in entry:
                data["temperature"] = self._safe_float(
                    entry["temperature"]
                )
            if "fan-speed1" in entry:
                data["fan_speed1"] = self._safe_int(
                    entry["fan-speed1"]
                )
            if "fan-speed2" in entry:
                data["fan_speed2"] = self._safe_int(
                    entry["fan-speed2"]
                )

            if data:
                events.append(
                    self._make_event(
                        event_type="health",
                        data=data,
                        tags={"collector": "health"},
                    )
                )

        logger.debug("Collected %d health events", len(events))
        return events
