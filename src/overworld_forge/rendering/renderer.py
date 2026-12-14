"""Render classified geographic grids as images."""

from collections.abc import Mapping
from pathlib import Path

import numpy as np
from PIL import Image

from overworld_forge.geography.rasterizer import Terrain
from overworld_forge.rendering.palette import (
    DEFAULT_PALETTE,
    RGBColor,
)


def render_map(
    grid: np.ndarray,
    palette: Mapping[Terrain, RGBColor] | None = None,
) -> Image.Image:
    """Render a classified terrain grid as an RGB image."""
    if grid.ndim != 2:
        raise ValueError("Terrain grid must be two-dimensional.")

    if grid.size == 0:
        raise ValueError("Terrain grid cannot be empty.")

    if not np.issubdtype(grid.dtype, np.integer):
        raise ValueError("Terrain grid must contain integers.")

    colors = DEFAULT_PALETTE if palette is None else palette

    terrain_ids = set(np.unique(grid).tolist())
    unknown_ids = terrain_ids - set(colors)

    if unknown_ids:
        raise ValueError(
            f"Missing palette colors for terrain IDs: {sorted(unknown_ids)}"
        )

    lookup = np.zeros((256, 3), dtype=np.uint8)

    for terrain, color in colors.items():
        if not 0 <= int(terrain) <= 255:
            raise ValueError("Terrain IDs must be between 0 and 255.")

        if len(color) != 3 or any(not 0 <= channel <= 255 for channel in color):
            raise ValueError(f"Invalid RGB color: {color}")

        lookup[int(terrain)] = color

    pixels = lookup[grid]

    return Image.fromarray(pixels)


def save_map(
    image: Image.Image,
    output_path: Path,
) -> Path:
    """Save a rendered map as a PNG image."""
    if output_path.suffix.lower() != ".png":
        raise ValueError("Output file must have a .png extension.")

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    image.save(output_path, format="PNG")

    return output_path
