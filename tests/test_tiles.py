from pathlib import Path

import pytest
from PIL import Image

from overworld_forge.export.tiles import (
    TilePyramid,
    calculate_max_zoom,
    export_tile_pyramid,
    export_zoom_level,
    render_zoom_level,
)


def test_tile_pyramid():
    pyramid = TilePyramid(max_zoom=3)

    assert pyramid.columns(0) == 2
    assert pyramid.rows(0) == 1
    assert pyramid.dimensions(0) == (512, 256)
    assert pyramid.dimensions(3) == (4096, 2048)
    assert pyramid.tile_count(3) == 128
    assert pyramid.total_tiles == 170


@pytest.mark.parametrize("max_zoom", [-1, -2])
def test_invalid_max_zoom(max_zoom):
    with pytest.raises(ValueError):
        TilePyramid(max_zoom=max_zoom)


@pytest.mark.parametrize("tile_size", [0, -256, 300])
def test_invalid_tile_size(tile_size):
    with pytest.raises(ValueError):
        TilePyramid(max_zoom=3, tile_size=tile_size)


@pytest.mark.parametrize("zoom", [-1, 4])
def test_invalid_zoom(zoom):
    pyramid = TilePyramid(max_zoom=3)

    with pytest.raises(ValueError):
        pyramid.dimensions(zoom)


@pytest.mark.parametrize(
    ("width", "height", "expected"),
    [
        (512, 256, 0),
        (1024, 512, 1),
        (2048, 1024, 2),
        (4096, 2048, 3),
        (8192, 4096, 4),
        (6000, 3000, 3),
    ],
)
def test_calculate_max_zoom(width, height, expected):
    assert calculate_max_zoom(width, height) == expected


@pytest.mark.parametrize(
    ("width", "height"),
    [
        (0, 0),
        (-512, -256),
        (512, 512),
        (256, 128),
    ],
)
def test_invalid_source_dimensions(width, height):
    with pytest.raises(ValueError):
        calculate_max_zoom(width, height)


def test_render_zoom_level():
    pyramid = TilePyramid(max_zoom=1, tile_size=16)

    with Image.new("RGB", (64, 32), "red") as image:
        with render_zoom_level(image, pyramid, 0) as result:
            assert result.size == (32, 16)
            assert result.getpixel((0, 0)) == (255, 0, 0)


def test_render_native_zoom():
    pyramid = TilePyramid(max_zoom=1, tile_size=16)

    with Image.new("RGB", (64, 32), "red") as image:
        with render_zoom_level(image, pyramid, 1) as result:
            assert result.size == image.size
            assert result is not image
            assert result.tobytes() == image.tobytes()


def test_render_preserves_palette():
    pyramid = TilePyramid(max_zoom=1, tile_size=16)

    with Image.new("RGB", (64, 32), "red") as image:
        image.paste((0, 0, 255), (32, 0, 64, 32))

        with render_zoom_level(image, pyramid, 0) as result:
            color_counts = result.getcolors(maxcolors=2)

            assert color_counts is not None

            colors = {color for _, color in color_counts}

            assert colors == {
                (255, 0, 0),
                (0, 0, 255),
            }


def test_render_invalid_aspect_ratio():
    pyramid = TilePyramid(max_zoom=0, tile_size=16)

    with Image.new("RGB", (64, 64)) as image:
        with pytest.raises(ValueError):
            render_zoom_level(image, pyramid, 0)


def test_render_exceeds_native_resolution():
    pyramid = TilePyramid(max_zoom=2, tile_size=16)

    with Image.new("RGB", (64, 32)) as image:
        with pytest.raises(ValueError):
            render_zoom_level(image, pyramid, 2)


def test_export_zoom_level(tmp_path: Path):
    pyramid = TilePyramid(max_zoom=0, tile_size=16)

    with Image.new("RGB", (32, 16), "red") as image:
        image.paste((0, 0, 255), (16, 0, 32, 16))

        count = export_zoom_level(
            image,
            pyramid,
            0,
            tmp_path,
        )

    assert count == 2

    with Image.open(tmp_path / "0" / "0" / "0.png") as tile:
        assert tile.size == (16, 16)
        assert tile.getpixel((0, 0)) == (255, 0, 0)

    with Image.open(tmp_path / "0" / "1" / "0.png") as tile:
        assert tile.size == (16, 16)
        assert tile.getpixel((0, 0)) == (0, 0, 255)


def test_export_tile_pyramid(tmp_path: Path):
    pyramid = TilePyramid(max_zoom=2, tile_size=16)

    with Image.new("RGB", (128, 64), "green") as image:
        count = export_tile_pyramid(
            image,
            pyramid,
            tmp_path,
        )

    assert count == 42
    assert len(list(tmp_path.rglob("*.png"))) == 42


def test_export_exceeds_native_zoom(tmp_path: Path):
    pyramid = TilePyramid(max_zoom=3, tile_size=16)

    with Image.new("RGB", (64, 32)) as image:
        with pytest.raises(ValueError):
            export_tile_pyramid(
                image,
                pyramid,
                tmp_path,
            )

    assert not list(tmp_path.rglob("*.png"))
