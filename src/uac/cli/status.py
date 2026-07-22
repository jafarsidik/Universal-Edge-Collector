"""Status command - shows collector status."""

import typer

from uac.config.manager import ConfigManager
from uac.core.health import HealthChecker


def status_command() -> None:
    """Show current collector status."""
    config_manager = ConfigManager()
    config = config_manager.load()
    health = HealthChecker()
    status = health.get_status()

    typer.echo("=== Universal Edge Collector Status ===")
    typer.echo(f"Version    : {status.version}")
    typer.echo(f"Hostname   : {status.hostname}")
    typer.echo(f"Platform   : {status.platform}")
    typer.echo(f"Status     : {status.status}")
    typer.echo(f"Uptime     : {status.uptime:.0f}s")
    typer.echo(f"Cloud URL  : {config.cloud_url or 'Not configured'}")
    typer.echo(f"Collector ID: {config.collector_id or 'Not enrolled'}")
