"""Root CLI application - assembles all commands."""

import typer

from uac.cli.install import install_command
from uac.cli.start import start_command
from uac.cli.status import status_command
from uac.cli.uninstall import uninstall_command
from uac.version import __version__

app = typer.Typer(
    name="uac",
    help="Universal Edge Collector - Enterprise Monitoring Agent",
    no_args_is_help=True,
)

app.command(name="start")(start_command)
app.command(name="status")(status_command)
app.command(name="install")(install_command)
app.command(name="uninstall")(uninstall_command)


@app.command()
def version() -> None:
    """Show collector version information."""
    import platform

    typer.echo(f"Universal Edge Collector v{__version__}")
    typer.echo(f"Python  : {platform.python_version()}")
    typer.echo(f"Platform: {platform.platform()}")
