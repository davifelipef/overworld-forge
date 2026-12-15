"""World map generation and tile export orchestration."""

from pathlib import Path

import typer
from PIL import Image

from overworld_forge.export.metadata import (
    build_metadata,
    export_metadata,
)
from overworld_forge.export.tiles import (
    TilePyramid,
    calculate_max_zoom,
    export_tile_pyramid,
)
from overworld_forge.geography.classifier import classify_terrain
from overworld_forge.geography.loader import load_all
from overworld_forge.geography.rasterizer import (
    rasterize_world,
    validate_dimensions,
)
from overworld_forge.rendering.renderer import (
    render_map,
    save_map,
)


def generate_world(
    width: int,
    height: int,
    data_dir: Path,
    output: Path,
) -> Path:
    """Generate and save a classified world map."""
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

    typer.echo("Classifying geographic terrain...")
    grid = classify_terrain(grid)

    typer.echo("Rendering map...")
    image = render_map(grid)

    typer.echo("Exporting PNG...")
    result = save_map(image, output)

    typer.echo(f"Map generated successfully: {result}")

    return result


def export_world(
    input_path: Path,
    output_dir: Path,
    tile_size: int,
    max_zoom: int | None = None,
) -> int:
    """Export map tiles and geographic metadata."""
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

        return exported_tiles
