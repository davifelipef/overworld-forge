"""Command-line interface for OverworldForge."""

from pathlib import Path
from typing import Annotated

import typer

from overworld_forge import __version__
from overworld_forge.build import (
    export_world,
    generate_world,
)
from overworld_forge.config import (
    DEFAULT_DATA_DIR,
    DEFAULT_HEIGHT,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_OUTPUT_PATH,
    DEFAULT_TILE_SIZE,
    DEFAULT_WIDTH,
)
from overworld_forge.geography.downloader import download_all
from overworld_forge.preview import serve_preview
from overworld_forge.preview_build import prepare_preview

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
        generate_world(
            width=width,
            height=height,
            data_dir=data_dir,
            output=output,
        )

    except (OSError, ValueError) as error:
        typer.echo(f"Generation failed: {error}", err=True)
        raise typer.Exit(code=1) from error


@app.command("export")
def export_map(
    input_path: Annotated[
        Path,
        typer.Option(
            "--input",
            "-i",
            help="Source world map PNG image.",
        ),
    ] = DEFAULT_OUTPUT_PATH,
    output_dir: Annotated[
        Path,
        typer.Option(
            "--output-dir",
            "-o",
            help="Directory for tiles and geographic metadata.",
        ),
    ] = DEFAULT_OUTPUT_DIR,
    tile_size: Annotated[
        int,
        typer.Option(
            "--tile-size",
            help="Tile dimensions in pixels.",
        ),
    ] = DEFAULT_TILE_SIZE,
    max_zoom: Annotated[
        int | None,
        typer.Option(
            "--max-zoom",
            help="Maximum zoom level. Defaults to native resolution.",
        ),
    ] = None,
) -> None:
    """Export a world map as tiles and geographic metadata."""
    try:
        export_world(
            input_path=input_path,
            output_dir=output_dir,
            tile_size=tile_size,
            max_zoom=max_zoom,
        )

    except (OSError, ValueError) as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error


@app.command()
def preview(
    data_dir: Annotated[
        Path,
        typer.Option(
            "--data-dir",
            "-d",
            help="Directory containing generated map files.",
        ),
    ] = DEFAULT_OUTPUT_DIR,
    source_dir: Annotated[
        Path,
        typer.Option(
            "--source-dir",
            help="Geographic data storage directory.",
        ),
    ] = DEFAULT_DATA_DIR,
    port: Annotated[
        int,
        typer.Option(
            "--port",
            "-p",
            min=0,
            max=65535,
            help="Local preview server port.",
        ),
    ] = 8000,
    open_browser: Annotated[
        bool,
        typer.Option(
            "--open-browser/--no-browser",
            help="Automatically open the map viewer.",
        ),
    ] = True,
    force: Annotated[
        bool,
        typer.Option(
            "--force",
            help="Force map and tile regeneration.",
        ),
    ] = False,
) -> None:
    """Prepare and preview a world map in the browser."""
    try:
        prepare_preview(
            output_dir=data_dir,
            data_dir=source_dir,
            force=force,
        )

        serve_preview(
            data_dir=data_dir,
            port=port,
            open_browser=open_browser,
        )

    except (OSError, ValueError) as error:
        typer.echo(f"Preview failed: {error}", err=True)
        raise typer.Exit(code=1) from error


if __name__ == "__main__":
    app()
