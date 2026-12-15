"""Rasterize geographic data into classified terrain grids."""

from enum import IntEnum

import geopandas as gpd
import numpy as np
from affine import Affine
from rasterio.features import rasterize


class Terrain(IntEnum):
    """Supported geographic terrain types."""

    OCEAN = 0
    LAND = 1
    LAKE = 2
    BORDER = 3
    MOUNTAIN = 4
    FOREST = 5
    SHRUBLAND = 6
    SAVANNA = 7
    GRASSLAND = 8
    WETLAND = 9
    ICE = 10
    BARREN = 11
    ANTARCTIC_ICE = 12
    ANTARCTIC_SHELF = 13
    ANTARCTIC_MOUNTAIN = 14
    ANTARCTIC_ROCK = 15


WORLD_BOUNDS = (-180.0, -90.0, 180.0, 90.0)


def validate_dimensions(width: int, height: int) -> None:
    """Validate global map dimensions."""
    if width <= 0 or height <= 0:
        raise ValueError("Map dimensions must be positive.")

    if width != height * 2:
        raise ValueError("Global maps must have a 2:1 aspect ratio.")


def geographic_to_pixel(
    longitude: float,
    latitude: float,
    width: int,
    height: int,
) -> tuple[float, float]:
    """Convert geographic coordinates into image coordinates."""
    validate_dimensions(width, height)

    if not -180 <= longitude <= 180:
        raise ValueError("Longitude must be between -180 and 180.")

    if not -90 <= latitude <= 90:
        raise ValueError("Latitude must be between -90 and 90.")

    x = (longitude + 180) / 360 * width
    y = (90 - latitude) / 180 * height

    return x, y


def pixel_to_geographic(
    x: float,
    y: float,
    width: int,
    height: int,
) -> tuple[float, float]:
    """Convert image coordinates into geographic coordinates."""
    validate_dimensions(width, height)

    if not 0 <= x <= width:
        raise ValueError("X coordinate is outside the map.")

    if not 0 <= y <= height:
        raise ValueError("Y coordinate is outside the map.")

    longitude = x / width * 360 - 180
    latitude = 90 - y / height * 180

    return longitude, latitude


def rasterize_world(
    land: gpd.GeoDataFrame,
    lakes: gpd.GeoDataFrame,
    borders: gpd.GeoDataFrame,
    width: int,
    height: int,
) -> np.ndarray:
    """Generate a classified geographic raster."""
    validate_dimensions(width, height)

    west, south, east, north = WORLD_BOUNDS

    transform = Affine.translation(west, north) @ Affine.scale(
        (east - west) / width,
        (south - north) / height,
    )

    grid = np.full(
        (height, width),
        Terrain.OCEAN,
        dtype=np.uint8,
    )

    layers = (
        (land, Terrain.LAND),
        (lakes, Terrain.LAKE),
        (borders, Terrain.BORDER),
    )

    for frame, terrain in layers:
        shapes = [
            (geometry, int(terrain))
            for geometry in frame.geometry
            if geometry is not None and not geometry.is_empty
        ]

        if not shapes:
            continue

        rasterize(
            shapes=shapes,
            out=grid,
            transform=transform,
            all_touched=False,
        )

    return grid
