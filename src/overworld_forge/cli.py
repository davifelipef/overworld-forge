"""Command-line interface for OverworldForge."""

from pathlib import Path
from typing import Annotated

import typer

from overworld_forge import __version__
from overworld_forge.config import (
    DEFAULT_DATA_DIR,
    DEFAULT_HEIGHT,
    DEFAULT_OUTPUT_PATH,
    DEFAULT_WIDTH,
)
from overworld_forge.geography.downloader import download_all
from overworld_forge.geography.loader import load_all
from overworld_forge.geography.rasterizer import (
    rasterize_world,
    validate_dimensions,
)
from overworld_forge.rendering.renderer import (
    render_map,
    save_map,
)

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


@app.command()
def download(
    data_dir: Annotated[
        Path,
        typer.Option(help="Geographic data storage directory."),
    ] = DEFAULT_DATA_DIR,
    force: Annotated[
        bool,
        typer.Option(help="Download datasets again."),
    ] = False,
) -> None:
    """Download the required geographic datasets."""
    typer.echo("Preparing Natural Earth datasets...")

    try:
        datasets = download_all(data_dir, force=force)
    except (OSError, ValueError) as error:
        typer.echo(f"Download failed: {error}", err=True)
        raise typer.Exit(code=1) from error

    for dataset in datasets:
        typer.echo(f"Available: {dataset.name}")

    typer.echo("All geographic datasets are ready.")


@app.command()
def generate(
    width: Annotated[
        int,
        typer.Option(help="Map width in pixels."),
    ] = DEFAULT_WIDTH,
    height: Annotated[
        int,
        typer.Option(help="Map height in pixels."),
    ] = DEFAULT_HEIGHT,
    data_dir: Annotated[
        Path,
        typer.Option(help="Geographic data storage directory."),
    ] = DEFAULT_DATA_DIR,
    output: Annotated[
        Path,
        typer.Option(help="Output PNG file."),
    ] = DEFAULT_OUTPUT_PATH,
) -> None:
    """Generate a world map from geographic datasets."""
    try:
        validate_dimensions(width, height)

        if output.suffix.lower() != ".png":
            raise ValueError("Output file must have a .png extension.")

        typer.echo(f"Generating world map ({width}x{height})...")

        typer.echo("Loading geographic datasets...")
        datasets = load_all(data_dir)

        typer.echo("Rasterizing geographic layers...")
        grid = rasterize_world(
            land=datasets["ne_10m_land"],
            lakes=datasets["ne_10m_lakes"],
            borders=datasets["ne_10m_admin_0_boundary_lines_land"],
            width=width,
            height=height,
        )

        typer.echo("Rendering map...")
        image = render_map(grid)

        typer.echo("Exporting PNG...")
        result = save_map(image, output)

    except (OSError, ValueError) as error:
        typer.echo(f"Generation failed: {error}", err=True)
        raise typer.Exit(code=1) from error

    typer.echo(f"Map generated successfully: {result}")


if __name__ == "__main__":
    app()
