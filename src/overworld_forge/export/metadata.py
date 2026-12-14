import json
from pathlib import Path
from typing import Any

from overworld_forge import __version__
from overworld_forge.export.tiles import (
    TilePyramid,
    calculate_max_zoom,
)
from overworld_forge.geography.rasterizer import WORLD_BOUNDS

METADATA_SCHEMA_VERSION = "1.0"


def build_metadata(
    width: int,
    height: int,
    pyramid: TilePyramid,
    tile_url_template: str = "tiles/{z}/{x}/{y}.png",
) -> dict[str, Any]:
    """Build geographic metadata for a world map tile pyramid."""

    native_max_zoom = calculate_max_zoom(
        width,
        height,
        pyramid.tile_size,
    )

    if pyramid.max_zoom > native_max_zoom:
        raise ValueError(f"Maximum native zoom is {native_max_zoom}.")

    west, south, east, north = WORLD_BOUNDS

    levels = []

    for zoom in range(pyramid.max_zoom + 1):
        level_width, level_height = pyramid.dimensions(zoom)

        levels.append(
            {
                "zoom": zoom,
                "width": level_width,
                "height": level_height,
                "columns": pyramid.columns(zoom),
                "rows": pyramid.rows(zoom),
                "tile_count": pyramid.tile_count(zoom),
            }
        )

    return {
        "schema_version": METADATA_SCHEMA_VERSION,
        "generator": {
            "name": "OverworldForge",
            "version": __version__,
        },
        "projection": "equirectangular",
        "crs": "EPSG:4326",
        "bounds": {
            "west": west,
            "south": south,
            "east": east,
            "north": north,
        },
        "source_dimensions": {
            "width": width,
            "height": height,
        },
        "tile_size": pyramid.tile_size,
        "min_zoom": 0,
        "max_zoom": pyramid.max_zoom,
        "tile_scheme": "xyz",
        "tile_url_template": tile_url_template,
        "total_tiles": pyramid.total_tiles,
        "levels": levels,
    }


def export_metadata(
    metadata: dict[str, Any],
    output_path: Path,
) -> Path:
    """Export geographic metadata as a JSON file."""

    if output_path.suffix.lower() != ".json":
        raise ValueError("Metadata file must have a .json extension.")

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            metadata,
            file,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
        file.write("\n")

    return output_path
