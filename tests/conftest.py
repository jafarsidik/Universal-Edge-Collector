"""Test fixtures for the UAC test suite."""

import pytest

from uac.config.database import Database
from uac.config.manager import ConfigManager
from uac.config.models import CollectorConfig
from uac.core.health import HealthChecker
from uac.plugin.loader import PluginLoader
from uac.plugin.manager import PluginManager
from uac.plugin.registry import PluginInfo, PluginRegistry
from uac.queue.buffer import TelemetryBuffer


@pytest.fixture
def collector_config() -> CollectorConfig:
    """A default collector configuration for testing."""
    return CollectorConfig(
        cloud_url="https://test.cloud.example.com",
        enrollment_token="test-token-123",
        collector_id="test-collector-001",
        heartbeat_interval=30,
        plugin_path="plugins",
        log_level="DEBUG",
    )


@pytest.fixture
def config_manager(tmp_path) -> ConfigManager:
    """A ConfigManager using a temporary database."""
    db = Database()
    db.db_path = tmp_path / "test.db"
    db.initialize()
    return ConfigManager()


@pytest.fixture
def health_checker() -> HealthChecker:
    """A fresh health checker."""
    return HealthChecker()


@pytest.fixture
def telemetry_buffer() -> TelemetryBuffer:
    """A telemetry buffer with small sizes for testing."""
    return TelemetryBuffer(max_size=100, flush_size=10)


@pytest.fixture
def plugin_loader() -> PluginLoader:
    """A plugin loader."""
    return PluginLoader(plugin_dirs=["plugins"])


@pytest.fixture
def plugin_manager() -> PluginManager:
    """A plugin manager."""
    return PluginManager()


@pytest.fixture
def plugin_registry() -> PluginRegistry:
    """A plugin registry."""
    registry = PluginRegistry()
    registry.register(
        PluginInfo(
            name="test_plugin",
            vendor="test_vendor",
            category="firewall",
            version="1.0.0",
        )
    )
    return registry
