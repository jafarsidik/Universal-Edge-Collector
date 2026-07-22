import platform

import typer

from .version import __version__

app = typer.Typer()


@app.command()
def version() -> None:
    print("Universal Edge Collector")
    print(f"Version : {__version__}")
    print(f"Python  : {platform.python_version()}")


@app.command()
def start() -> None:
    print("Starting Universal Edge Collector...")
    print("Database initialized.")
    print("Runtime started.")


if __name__ == "__main__":
    app()
