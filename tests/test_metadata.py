import json
from pathlib import Path

import pytest

from overworld_forge import __version__
from overworld_forge.export.metadata import (
    METADATA_SCHEMA_VERSION,
    build_metadata,
    export_metadata,
)
from overworld_forge.export.tiles import TilePyramid


def test_build_metadata():
    pyramid = TilePyramid(max_zoom=3)

    metadata = build_metadata(4096, 2048, pyramid)

    assert metadata["schema_version"] == METADATA_SCHEMA_VERSION
    assert metadata["generator"]["name"] == "OverworldForge"
    assert metadata["generator"]["version"] == __version__
    assert metadata["projection"] == "equirectangular"
    assert metadata["crs"] == "EPSG:4326"
    assert metadata["tile_size"] == 256
    assert metadata["min_zoom"] == 0
    assert metadata["max_zoom"] == 3
    assert metadata["tile_scheme"] == "xyz"
    assert metadata["total_tiles"] == 170


def test_metadata_bounds():
    pyramid = TilePyramid(max_zoom=3)

    metadata = build_metadata(4096, 2048, pyramid)

    assert metadata["bounds"] == {
        "west": -180.0,
        "south": -90.0,
        "east": 180.0,
        "north": 90.0,
    }


def test_metadata_source_dimensions():
    pyramid = TilePyramid(max_zoom=3)

    metadata = build_metadata(4096, 2048, pyramid)

    assert metadata["source_dimensions"] == {
        "width": 4096,
        "height": 2048,
    }


def test_metadata_levels():
    pyramid = TilePyramid(max_zoom=3)

    metadata = build_metadata(4096, 2048, pyramid)

    assert len(metadata["levels"]) == 4

    assert metadata["levels"][3] == {
        "zoom": 3,
        "width": 4096,
        "height": 2048,
        "columns": 16,
        "rows": 8,
        "tile_count": 128,
    }


def test_custom_tile_url_template():
    pyramid = TilePyramid(max_zoom=3)

    metadata = build_metadata(
        4096,
        2048,
        pyramid,
        tile_url_template="maps/{z}/{x}/{y}.png",
    )

    assert metadata["tile_url_template"] == "maps/{z}/{x}/{y}.png"


def test_metadata_exceeds_native_zoom():
    pyramid = TilePyramid(max_zoom=4)

    with pytest.raises(ValueError):
        build_metadata(4096, 2048, pyramid)


def test_export_metadata(tmp_path: Path):
    pyramid = TilePyramid(max_zoom=3)
    metadata = build_metadata(4096, 2048, pyramid)

    output_path = tmp_path / "web" / "metadata.json"

    result = export_metadata(metadata, output_path)

    assert result == output_path
    assert output_path.is_file()

    with output_path.open(encoding="utf-8") as file:
        assert json.load(file) == metadata


def test_invalid_metadata_extension(tmp_path: Path):
    with pytest.raises(ValueError):
        export_metadata({}, tmp_path / "metadata.txt")
