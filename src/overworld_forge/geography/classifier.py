"""Apply geographic terrain layers to classified grids."""

import numpy as np

from overworld_forge.geography.rasterizer import Terrain


def apply_terrain_layer(
    grid: np.ndarray,
    mask: np.ndarray,
    terrain: Terrain,
) -> np.ndarray:
    """Apply a terrain mask exclusively to land pixels."""
    if grid.ndim != 2:
        raise ValueError("Terrain grid must be two-dimensional.")

    if mask.shape != grid.shape:
        raise ValueError("Terrain mask dimensions must match the grid.")

    if mask.dtype != np.bool_:
        raise ValueError("Terrain mask must be boolean.")

    result = grid.copy()

    result[mask & (grid == Terrain.LAND)] = terrain

    return result
