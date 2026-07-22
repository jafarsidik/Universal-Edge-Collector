"""Tests for plugin loader."""

from uac.plugin.loader import PluginLoader


def test_plugin_loader_init():
    """Test plugin loader initialization."""
    loader = PluginLoader(plugin_dirs=["plugins"])
    assert loader._plugin_dirs == ["plugins"]


def test_plugin_loader_custom_dirs():
    """Test plugin loader with custom directories."""
    loader = PluginLoader(plugin_dirs=["/custom/path", "plugins"])
    assert len(loader._plugin_dirs) == 2
