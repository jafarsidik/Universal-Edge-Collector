"""Plugin lifecycle manager - manages active plugin instances."""

import logging
from typing import Any

from uac.plugin.base import BasePlugin
from uac.plugin.loader import PluginLoader

logger = logging.getLogger(__name__)


class PluginManager:
    """Manages plugin lifecycle: load, configure, start, stop."""

    def __init__(self, loader: PluginLoader | None = None) -> None:
        self._loader = loader or PluginLoader()
        self._plugins: dict[str, BasePlugin] = {}
        self._plugin_classes: dict[str, type[BasePlugin]] = {}

    def load_all(self) -> None:
        """Discover and load all available plugins."""
        self._plugin_classes = self._loader.load_all()
        logger.info("Discovered %d plugins", len(self._plugin_classes))

    def activate(
        self, plugin_name: str, config: dict[str, Any]
    ) -> BasePlugin | None:
        """Activate a plugin with given configuration.

        Args:
            plugin_name: Name of the plugin to activate.
            config: Configuration dict for the plugin.

        Returns:
            Activated plugin instance, or None if not found.
        """
        plugin_class = self._plugin_classes.get(plugin_name)
        if not plugin_class:
            logger.warning("Plugin not found: %s", plugin_name)
            return None

        plugin = plugin_class()
        plugin.configure(config)
        plugin.start()
        self._plugins[plugin_name] = plugin
        logger.info("Activated plugin: %s", plugin_name)
        return plugin

    def deactivate(self, plugin_name: str) -> None:
        """Deactivate and stop a plugin."""
        plugin = self._plugins.pop(plugin_name, None)
        if plugin:
            plugin.stop()
            logger.info("Deactivated plugin: %s", plugin_name)

    def get_plugin(self, name: str) -> BasePlugin | None:
        """Get an active plugin by name."""
        return self._plugins.get(name)

    def get_active_plugins(self) -> list[BasePlugin]:
        """Get all active plugin instances."""
        return list(self._plugins.values())

    def unload_all(self) -> None:
        """Stop and unload all plugins."""
        for name in list(self._plugins.keys()):
            self.deactivate(name)
        self._loader.unload_all()
        self._plugin_classes.clear()
        logger.info("All plugins unloaded")
