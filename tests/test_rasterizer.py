"""Tests for geographic rasterization."""

import geopandas as gpd
import numpy as np
import pytest
from shapely.geometry import LineString, box

from overworld_forge.geography.rasterizer import (
    Terrain,
    geographic_to_pixel,
    pixel_to_geographic,
    rasterize_world,
    validate_dimensions,
)


def test_valid_dimensions() -> None:
    validate_dimensions(4096, 2048)


@pytest.mark.parametrize(
    ("width", "height"),
    [
        (0, 0),
        (-100, 50),
        (100, 100),
        (1920, 1080),
    ],
)
def test_invalid_dimensions(
    width: int,
    height: int,
) -> None:
    with pytest.raises(ValueError):
        validate_dimensions(width, height)


def test_geographic_origin() -> None:
    result = geographic_to_pixel(0, 0, 360, 180)

    assert result == (180, 90)


def test_geographic_corners() -> None:
    assert geographic_to_pixel(-180, 90, 360, 180) == (0, 0)

    assert geographic_to_pixel(180, -90, 360, 180) == (
        360,
        180,
    )


def test_coordinate_roundtrip() -> None:
    longitude = -46.6333
    latitude = -23.5505

    x, y = geographic_to_pixel(
        longitude,
        latitude,
        4096,
        2048,
    )

    result = pixel_to_geographic(
        x,
        y,
        4096,
        2048,
    )

    assert result == pytest.approx((longitude, latitude))


def test_invalid_longitude() -> None:
    with pytest.raises(ValueError):
        geographic_to_pixel(181, 0, 360, 180)


def test_invalid_latitude() -> None:
    with pytest.raises(ValueError):
        geographic_to_pixel(0, 91, 360, 180)


def test_rasterize_world() -> None:
    land = gpd.GeoDataFrame(
        geometry=[box(-90, -45, 90, 45)],
        crs="EPSG:4326",
    )

    lakes = gpd.GeoDataFrame(
        geometry=[box(-20, -10, 20, 10)],
        crs="EPSG:4326",
    )

    borders = gpd.GeoDataFrame(
        geometry=[LineString([(0, -45), (0, 45)])],
        crs="EPSG:4326",
    )

    result = rasterize_world(
        land,
        lakes,
        borders,
        width=360,
        height=180,
    )

    assert result.shape == (180, 360)
    assert result.dtype == np.uint8

    assert result[0, 0] == Terrain.OCEAN
    assert result[60, 120] == Terrain.LAND
    assert result[90, 170] == Terrain.LAKE
    assert result[90, 180] == Terrain.BORDER

    assert set(np.unique(result)) == {
        Terrain.OCEAN,
        Terrain.LAND,
        Terrain.LAKE,
        Terrain.BORDER,
    }
