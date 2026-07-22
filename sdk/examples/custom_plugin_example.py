"""Example custom plugin - demonstrates how to build a plugin using the SDK."""

from typing import Any

from sdk.base import PluginBase, PluginMeta
from sdk.decorators import plugin_metadata


@plugin_metadata(
    name="custom_rest_api",
    vendor="custom",
    category="application",
    version="0.1.0",
    description="Example plugin that collects data from a REST API",
)
class MyCustomPlugin(PluginBase):
    """Example custom plugin for REST API monitoring."""

    def __init__(self) -> None:
        super().__init__()
        self._api_url: str = ""
        self._api_key: str = ""

    @property
    def name(self) -> str:
        return "custom_rest_api"

    @property
    def vendor(self) -> str:
        return "custom"

    @property
    def category(self) -> str:
        return "application"

    def configure(self, config: dict[str, Any]) -> None:
        self._api_url = config.get("api_url", "")
        self._api_key = config.get("api_key", "")
        self._configured = True

    def collect(self) -> list[dict[str, Any]]:
        """Collect data from the REST API."""
        events: list[dict[str, Any]] = []

        try:
            data = self.api_get(
                self._api_url,
                headers={"Authorization": f"Bearer {self._api_key}"},
            )
            events.append(
                self.create_event(
                    event_type="api_response",
                    source_id=self._api_url,
                    data={"status": data.get("status", "unknown")},
                )
            )
        except Exception as e:
            events.append(
                self.create_event(
                    event_type="api_error",
                    source_id=self._api_url,
                    data={"error": str(e)},
                )
            )

        return events
