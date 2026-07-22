"""Uninstall command - fully removes the collector."""

import shutil
import subprocess
from pathlib import Path

import typer

from uac.config.database import DATABASE_NAME
from uac.registry.service import RegistryService

SERVICE_NAME = "uac-collector"
SERVICE_FILE = Path(f"/etc/systemd/system/{SERVICE_NAME}.service")
CONFIG_DIR = Path("/etc/uac")


def uninstall_command(
    force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation"),
    keep_config: bool = typer.Option(False, "--keep-config", help="Keep config files"),
    deregister: bool = typer.Option(
        True, "--deregister/--no-deregister", help="Deregister from cloud"
    ),
) -> None:
    """Fully uninstall the Universal Edge Collector."""
    if not force:
        confirm = typer.confirm("This will remove all collector data. Continue?")
        if not confirm:
            typer.echo("Aborted.")
            raise typer.Exit(0)

    removed: list[str] = []

    # 1. Stop systemd service
    if _is_service_active():
        typer.echo("Stopping service...")
        subprocess.run(
            ["systemctl", "stop", SERVICE_NAME],
            capture_output=True,
        )
        removed.append(f"Stopped service: {SERVICE_NAME}")

    # 2. Remove systemd service file
    if SERVICE_FILE.exists():
        SERVICE_FILE.unlink()
        subprocess.run(["systemctl", "daemon-reload"], capture_output=True)
        removed.append(f"Removed: {SERVICE_FILE}")

    # 3. Remove config directory
    if not keep_config and CONFIG_DIR.exists():
        shutil.rmtree(CONFIG_DIR)
        removed.append(f"Removed: {CONFIG_DIR}")

    # 4. Remove SQLite database
    db_path = Path(DATABASE_NAME)
    if db_path.exists():
        db_path.unlink()
        removed.append(f"Removed: {db_path}")

    # 5. Deregister from cloud
    if deregister:
        typer.echo("Deregistering from cloud...")
        registry = RegistryService()
        result = registry.deregister()
        if result and not result.get("error"):
            removed.append("Deregistered from cloud platform")
        else:
            typer.echo("Warning: Cloud deregistration failed (removed locally)")

    # Summary
    typer.echo("")
    typer.echo("=== Uninstall Complete ===")
    if removed:
        for item in removed:
            typer.echo(f"  [removed] {item}")
    else:
        typer.echo("  Nothing to remove.")

    typer.echo("")
    typer.echo("Note: The 'uac' command itself was not removed.")
    typer.echo("To remove it: pip3 uninstall uac")


def _is_service_active() -> bool:
    result = subprocess.run(
        ["systemctl", "is-active", SERVICE_NAME],
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() == "active"
