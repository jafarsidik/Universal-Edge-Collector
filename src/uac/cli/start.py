"""Start command - launches the collector."""

import logging

import typer

from uac.config.manager import ConfigManager
from uac.core.engine import CollectorEngine
from uac.core.health import HealthChecker
from uac.core.scheduler import TaskScheduler
from uac.plugin.loader import PluginLoader
from uac.plugin.manager import PluginManager
from uac.queue.buffer import TelemetryBuffer
from uac.transport.client import TransportClient
from uac.utils.logging import setup_logging

logger = logging.getLogger(__name__)


def start_command(
    log_level: str = typer.Option("INFO", help="Log level"),
    config_file: str | None = typer.Option(None, help="Config file path"),
) -> None:
    """Start the Universal Edge Collector."""
    setup_logging(level=log_level)
    typer.echo("Starting Universal Edge Collector...")

    config_manager = ConfigManager()
    config = config_manager.load()

    if not config.cloud_url:
        typer.echo("Error: Collector not enrolled. Run 'uac install' first.")
        raise typer.Exit(1)

    transport = TransportClient(config.cloud_url)
    plugin_loader = PluginLoader(plugin_dirs=[config.plugin_path])
    plugin_manager = PluginManager(loader=plugin_loader)
    buffer = TelemetryBuffer()
    health = HealthChecker()
    scheduler = TaskScheduler()

    engine = CollectorEngine(
        config=config_manager,
        plugin_manager=plugin_manager,
        buffer=buffer,
        transport=transport,
    )

    try:
        health.mark_running()
        scheduler.start()
        engine.start()
    except KeyboardInterrupt:
        pass
    finally:
        health.mark_stopping()
        scheduler.stop()
        engine.stop()
        health.mark_stopped()
        typer.echo("Collector stopped.")
