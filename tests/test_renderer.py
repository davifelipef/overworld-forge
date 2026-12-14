"""Tests for map rendering and image export."""

from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from overworld_forge.geography.rasterizer import Terrain
from overworld_forge.rendering.palette import DEFAULT_PALETTE
from overworld_forge.rendering.renderer import (
    render_map,
    save_map,
)


def test_render_map() -> None:
    grid = np.array(
        [
            [Terrain.OCEAN, Terrain.LAND],
            [Terrain.LAKE, Terrain.BORDER],
        ],
        dtype=np.uint8,
    )

    image = render_map(grid)

    assert image.size == (2, 2)
    assert image.mode == "RGB"

    assert image.getpixel((0, 0)) == DEFAULT_PALETTE[Terrain.OCEAN]
    assert image.getpixel((1, 0)) == DEFAULT_PALETTE[Terrain.LAND]
    assert image.getpixel((0, 1)) == DEFAULT_PALETTE[Terrain.LAKE]
    assert image.getpixel((1, 1)) == DEFAULT_PALETTE[Terrain.BORDER]


def test_custom_palette() -> None:
    grid = np.array(
        [[Terrain.OCEAN, Terrain.LAND]],
        dtype=np.uint8,
    )

    palette = {
        Terrain.OCEAN: (0, 0, 255),
        Terrain.LAND: (0, 255, 0),
    }

    image = render_map(grid, palette)

    assert image.getpixel((0, 0)) == (0, 0, 255)
    assert image.getpixel((1, 0)) == (0, 255, 0)


def test_invalid_grid_dimensions() -> None:
    grid = np.zeros((2, 2, 3), dtype=np.uint8)

    with pytest.raises(ValueError, match="two-dimensional"):
        render_map(grid)


def test_empty_grid() -> None:
    grid = np.empty((0, 0), dtype=np.uint8)

    with pytest.raises(ValueError, match="empty"):
        render_map(grid)


def test_invalid_grid_dtype() -> None:
    grid = np.zeros((2, 2), dtype=np.float32)

    with pytest.raises(ValueError, match="integers"):
        render_map(grid)


def test_unknown_terrain() -> None:
    grid = np.array([[255]], dtype=np.uint8)

    with pytest.raises(ValueError, match="Missing palette"):
        render_map(grid)


def test_save_map(tmp_path: Path) -> None:
    image = Image.new("RGB", (100, 50))

    output = tmp_path / "maps" / "world.png"

    result = save_map(image, output)

    assert result == output
    assert output.is_file()

    with Image.open(output) as saved:
        assert saved.size == (100, 50)
        assert saved.format == "PNG"


def test_invalid_output_extension(tmp_path: Path) -> None:
    image = Image.new("RGB", (100, 50))

    with pytest.raises(ValueError, match="png"):
        save_map(image, tmp_path / "world.jpg")
