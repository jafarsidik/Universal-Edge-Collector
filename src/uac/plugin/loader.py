"""Dynamic plugin loader - discovers and loads plugins at runtime."""

import importlib
import importlib.util
import logging
from pathlib import Path
from typing import Any

from uac.plugin.base import BasePlugin

logger = logging.getLogger(__name__)

PLUGIN_ENTRY_POINT = "uac.plugins"


class PluginLoader:
    """Dynamically loads plugins from filesystem or entry points."""

    def __init__(self, plugin_dirs: list[str] | None = None) -> None:
        self._plugin_dirs = plugin_dirs or ["plugins"]
        self._loaded_modules: dict[str, Any] = {}

    def load_plugin(self, plugin_path: str) -> type[BasePlugin] | None:
        """Load a single plugin from a filesystem path."""
        path = Path(plugin_path)
        plugin_file = path / "plugin.py"

        if not plugin_file.exists():
            logger.warning("Plugin file not found: %s", plugin_file)
            return None

        try:
            spec = importlib.util.spec_from_file_location(
                f"uac_plugin_{path.name}",
                str(plugin_file),
            )
            if spec is None or spec.loader is None:
                return None

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            self._loaded_modules[path.name] = module

            plugin_class: type[BasePlugin] | None = getattr(module, "Plugin", None)
            if plugin_class and issubclass(plugin_class, BasePlugin):
                return plugin_class

            logger.warning(
                "No valid Plugin class found in %s", plugin_file
            )
            return None

        except Exception:
            logger.exception("Failed to load plugin from %s", plugin_file)
            return None

    def load_all(self) -> dict[str, type[BasePlugin]]:
        """Load all plugins from configured directories."""
        plugins: dict[str, type[BasePlugin]] = {}

        for plugin_dir in self._plugin_dirs:
            base_path = Path(plugin_dir)
            if not base_path.exists():
                logger.debug("Plugin directory not found: %s", plugin_dir)
                continue

            for child in base_path.iterdir():
                if child.is_dir() and (child / "plugin.py").exists():
                    plugin_class = self.load_plugin(str(child))
                    if plugin_class:
                        instance = plugin_class()
                        plugins[instance.name] = plugin_class
                        logger.info(
                            "Loaded plugin: %s (%s)",
                            instance.name,
                            instance.vendor,
                        )

        return plugins

    def unload_all(self) -> None:
        """Unload all loaded plugin modules."""
        self._loaded_modules.clear()
        logger.debug("All plugin modules unloaded")
