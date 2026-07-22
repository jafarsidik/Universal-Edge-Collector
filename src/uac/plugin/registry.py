"""Plugin registry - maps plugin names to their metadata."""

from dataclasses import dataclass
from typing import Any


@dataclass
class PluginInfo:
    """Metadata about a registered plugin."""

    name: str
    vendor: str
    category: str
    version: str
    enabled: bool = True
    config: dict[str, Any] | None = None


class PluginRegistry:
    """Registry of all known plugins and their configurations."""

    def __init__(self) -> None:
        self._registry: dict[str, PluginInfo] = {}

    def register(self, info: PluginInfo) -> None:
        """Register a plugin."""
        self._registry[info.name] = info

    def unregister(self, name: str) -> None:
        """Unregister a plugin."""
        self._registry.pop(name, None)

    def get(self, name: str) -> PluginInfo | None:
        """Get plugin info by name."""
        return self._registry.get(name)

    def list_all(self) -> list[PluginInfo]:
        """List all registered plugins."""
        return list(self._registry.values())

    def list_by_category(self, category: str) -> list[PluginInfo]:
        """List plugins filtered by category."""
        return [
            info
            for info in self._registry.values()
            if info.category == category
        ]

    def list_enabled(self) -> list[PluginInfo]:
        """List only enabled plugins."""
        return [
            info for info in self._registry.values() if info.enabled
        ]
