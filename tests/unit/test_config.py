"""Tests for configuration management."""

from uac.config.models import CollectorConfig


def test_collector_config_defaults():
    """Test default config values."""
    config = CollectorConfig()
    assert config.cloud_url == ""
    assert config.enrollment_token == ""
    assert config.collector_id == ""
    assert config.heartbeat_interval == 30
    assert config.log_level == "INFO"


def test_collector_config_custom():
    """Test custom config values."""
    config = CollectorConfig(
        cloud_url="https://cloud.example.com",
        enrollment_token="abc-123",
        collector_id="collector-001",
        heartbeat_interval=60,
        log_level="DEBUG",
    )
    assert config.cloud_url == "https://cloud.example.com"
    assert config.heartbeat_interval == 60


def test_collector_config_model_dump():
    """Test config serialization."""
    config = CollectorConfig(cloud_url="https://test.com")
    data = config.model_dump()
    assert isinstance(data, dict)
    assert data["cloud_url"] == "https://test.com"
    assert "heartbeat_interval" in data
