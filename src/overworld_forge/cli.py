"""Command-line interface for OverworldForge."""

from pathlib import Path
from typing import Annotated

import typer
from PIL import Image

from overworld_forge import __version__
from overworld_forge.config import (
    DEFAULT_DATA_DIR,
    DEFAULT_HEIGHT,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_OUTPUT_PATH,
    DEFAULT_TILE_SIZE,
    DEFAULT_WIDTH,
)
from overworld_forge.export.metadata import (
    build_metadata,
    export_metadata,
)
from overworld_forge.export.tiles import (
    TilePyramid,
    calculate_max_zoom,
    export_tile_pyramid,
)
from overworld_forge.geography.classifier import apply_terrain_layer
from overworld_forge.geography.downloader import download_all
from overworld_forge.geography.layers import load_terrain_layer
from overworld_forge.geography.loader import load_all
from overworld_forge.geography.rasterizer import (
    Terrain,
    rasterize_world,
    validate_dimensions,
)
from overworld_forge.preview import serve_preview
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

        typer.echo("Loading mountain terrain layer...")
        mountains = load_terrain_layer(
            "mountains",
            width,
            height,
        )

        typer.echo("Classifying mountain terrain...")
        grid = apply_terrain_layer(
            grid,
            mountains,
            Terrain.MOUNTAIN,
        )

        typer.echo("Rendering map...")
        image = render_map(grid)

        typer.echo("Exporting PNG...")
        result = save_map(image, output)

    except (OSError, ValueError) as error:
        typer.echo(f"Generation failed: {error}", err=True)
        raise typer.Exit(code=1) from error

    typer.echo(f"Map generated successfully: {result}")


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

    try:
        with Image.open(input_path) as image:
            if image.format != "PNG":
                raise ValueError("Source image must be a PNG file.")

            native_max_zoom = calculate_max_zoom(
                image.width,
                image.height,
                tile_size,
            )

            pyramid = TilePyramid(
                max_zoom=(native_max_zoom if max_zoom is None else max_zoom),
                tile_size=tile_size,
            )

            metadata = build_metadata(
                image.width,
                image.height,
                pyramid,
            )

            tiles_dir = output_dir / "tiles"
            metadata_path = output_dir / "metadata.json"

            if tiles_dir.exists() and any(tiles_dir.iterdir()):
                raise ValueError(
                    "Tiles directory is not empty. "
                    "Remove existing tiles or choose another output directory."
                )

            typer.echo("Exporting world map...")
            typer.echo(f"Source resolution: {image.width} x {image.height}")
            typer.echo(f"Tile size: {tile_size} x {tile_size}")
            typer.echo(f"Maximum zoom: {pyramid.max_zoom}")
            typer.echo(f"Expected tiles: {pyramid.total_tiles}")

            exported_tiles = export_tile_pyramid(
                image,
                pyramid,
                tiles_dir,
            )

            export_metadata(metadata, metadata_path)

            typer.echo(f"Exported tiles: {exported_tiles}")
            typer.echo(f"Tiles directory: {tiles_dir}")
            typer.echo(f"Metadata: {metadata_path}")
            typer.echo("Export completed successfully.")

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
            help="Directory containing exported map tiles and metadata.",
        ),
    ] = DEFAULT_OUTPUT_DIR,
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
) -> None:
    """Preview an exported world map in the browser."""
    try:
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
