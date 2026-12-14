"""Command-line interface for OverworldForge."""

import typer

from overworld_forge import __version__

app = typer.Typer(
    name="overworld-forge",
    help="Turn real-world geography into retro game maps.",
    no_args_is_help=True,
)


@app.command()
def version() -> None:
    """Display the installed version."""
    typer.echo(f"OverworldForge {__version__}")


@app.command()
def info() -> None:
    """Display information about OverworldForge."""
    typer.echo("OverworldForge")
    typer.echo("Turn real-world geography into retro game maps.")


if __name__ == "__main__":
    app()
