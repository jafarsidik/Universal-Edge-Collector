"""Base collector class for MikroTik data collectors."""

import logging
from abc import ABC, abstractmethod
from datetime import UTC, datetime
from typing import Any

logger = logging.getLogger(__name__)


class BaseCollector(ABC):
    """Base class for all MikroTik data collectors."""

    def __init__(
        self,
        device_id: str,
        host: str,
    ) -> None:
        self._device_id = device_id
        self._host = host

    @property
    @abstractmethod
    def collector_name(self) -> str:
        """Name of this collector (e.g. 'interface', 'system')."""

    @abstractmethod
    def collect(
        self, client: Any
    ) -> list[dict[str, Any]]:
        """Collect data from MikroTik device.

        Args:
            client: MikroTikClient instance (connected).

        Returns:
            List of normalized telemetry event dicts.
        """

    def _make_event(
        self,
        event_type: str,
        data: dict[str, Any],
        severity: str = "info",
        tags: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        return {
            "timestamp": datetime.now(UTC).isoformat(),
            "source_type": "firewall",
            "source_vendor": "mikrotik",
            "source_id": self._device_id,
            "event_type": event_type,
            "severity": severity,
            "data": data,
            "tags": tags or {},
        }

    def _safe_int(self, value: Any, default: int = 0) -> int:
        try:
            return int(value)
        except (ValueError, TypeError):
            return default

    def _safe_float(self, value: Any, default: float = 0.0) -> float:
        try:
            return float(value)
        except (ValueError, TypeError):
            return default
