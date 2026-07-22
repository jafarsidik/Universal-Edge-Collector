"""Plugin SDK base classes for third-party plugin development.

This module provides the public API that plugin developers should use.
Import from this module to build custom plugins:

    from sdk.base import BasePlugin, PluginMeta
"""

from dataclasses import dataclass, field
from typing import Any

from uac.plugin.base import BasePlugin
from uac.plugin.models import TelemetryEvent, Severity


@dataclass
class PluginMeta:
    """Metadata for plugin registration."""

    name: str
    vendor: str
    category: str
    version: str = "0.1.0"
    description: str = ""
    author: str = ""
    min_collector_version: str = "0.1.0"


class PluginBase(BasePlugin):
    """Extended base class for plugin developers.

    Provides additional helper methods beyond the core BasePlugin.
    """

    def create_event(
        self,
        event_type: str,
        source_id: str,
        data: dict[str, Any],
        severity: Severity = Severity.INFO,
        tags: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Helper to create a normalized telemetry event.

        Args:
            event_type: Type of event (traffic, log, metric, alert).
            source_id: Unique identifier of the source device.
            data: Event payload data.
            severity: Event severity level.
            tags: Additional metadata tags.

        Returns:
            Dictionary matching TelemetryEvent schema.
        """
        event = TelemetryEvent(
            source_type=self.category,
            source_vendor=self.vendor,
            source_id=source_id,
            event_type=event_type,
            severity=severity,
            data=data,
            tags=tags or {},
        )
        return event.model_dump(mode="json")

    def api_get(
        self, url: str, headers: dict[str, str] | None = None
    ) -> dict[str, Any]:
        """Helper for making GET requests to device APIs."""
        import httpx

        response = httpx.get(url, headers=headers or {}, timeout=30)
        response.raise_for_status()
        return response.json()

    def api_post(
        self,
        url: str,
        payload: dict[str, Any],
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Helper for making POST requests to device APIs."""
        import httpx

        response = httpx.post(
            url, json=payload, headers=headers or {}, timeout=30
        )
        response.raise_for_status()
        return response.json()
