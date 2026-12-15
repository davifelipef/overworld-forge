"""Apply geographic terrain layers to classified grids."""

import numpy as np

from overworld_forge.geography.layers import (
    load_antarctic_layer,
    load_terrain_layer,
)
from overworld_forge.geography.rasterizer import Terrain

TERRAIN_LAYERS = (
    ("ice", Terrain.ICE),
    ("mountains", Terrain.MOUNTAIN),
    ("wetlands", Terrain.WETLAND),
    ("forests", Terrain.FOREST),
    ("savannas", Terrain.SAVANNA),
    ("shrublands", Terrain.SHRUBLAND),
    ("grasslands", Terrain.GRASSLAND),
    ("barren", Terrain.BARREN),
)

ANTARCTIC_CLASSES = {
    1: Terrain.ANTARCTIC_ICE,
    2: Terrain.ANTARCTIC_SHELF,
    3: Terrain.ANTARCTIC_MOUNTAIN,
    4: Terrain.ANTARCTIC_ROCK,
}


def apply_terrain_layer(
    grid: np.ndarray,
    mask: np.ndarray,
    terrain: Terrain,
) -> np.ndarray:
    """Apply a terrain mask exclusively to unclassified land."""

    if grid.ndim != 2:
        raise ValueError("Terrain grid must be two-dimensional.")

    if mask.shape != grid.shape:
        raise ValueError("Terrain mask dimensions must match the grid.")

    if mask.dtype != np.bool_:
        raise ValueError("Terrain mask must be boolean.")

    result = grid.copy()

    result[mask & (grid == Terrain.LAND)] = terrain

    return result


def classify_terrain(grid: np.ndarray) -> np.ndarray:
    """Classify land using bundled geographic terrain layers."""
    if grid.ndim != 2:
        raise ValueError("Terrain grid must be two-dimensional.")

    height, width = grid.shape
    result = grid.copy()

    for name, terrain in TERRAIN_LAYERS:
        mask = load_terrain_layer(name, width, height)
        result[mask & (result == Terrain.LAND)] = terrain
        del mask

    return classify_antarctica(result)


def classify_antarctica(grid: np.ndarray) -> np.ndarray:
    """Apply the independent Antarctic terrain classification."""
    if grid.ndim != 2:
        raise ValueError("Terrain grid must be two-dimensional.")

    height, width = grid.shape

    layer = load_antarctic_layer(width, height)
    result = grid.copy()

    for value, terrain in ANTARCTIC_CLASSES.items():
        result[layer == value] = terrain

    return result
