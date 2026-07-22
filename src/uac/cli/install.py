"""Install command - enrolls collector with cloud platform."""

import typer

from uac.registry.service import RegistryService


def install_command(
    cloud_url: str = typer.Option(..., help="Cloud platform URL"),
    token: str = typer.Option(..., help="Enrollment token"),
) -> None:
    """Enroll this collector with the cloud platform."""
    typer.echo("Enrolling collector with cloud platform...")
    typer.echo(f"Cloud URL: {cloud_url}")

    registry = RegistryService()
    result = registry.enroll(cloud_url=cloud_url, token=token)

    typer.echo("Enrollment successful!")
    typer.echo(f"Collector ID: {result.get('collector_id', 'unknown')}")
    typer.echo("Collector is ready. Run 'uac start' to begin.")
