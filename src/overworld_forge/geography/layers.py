"""Load bundled geographic terrain layers."""

import warnings
from importlib.resources import files

import numpy as np
from PIL import Image

from overworld_forge.geography.rasterizer import validate_dimensions

TERRAIN_LAYER_WIDTH = 16384
TERRAIN_LAYER_HEIGHT = 8192


def load_terrain_layer(
    name: str,
    width: int,
    height: int,
) -> np.ndarray:
    """Load and resize a bundled binary terrain mask."""
    validate_dimensions(width, height)

    resource = (
        files("overworld_forge")
        .joinpath("assets")
        .joinpath("terrain")
        .joinpath(f"{name}.png")
    )

    if not resource.is_file():
        raise FileNotFoundError(f"Terrain layer not found: {name}")

    with resource.open("rb") as source:
        with warnings.catch_warnings():
            warnings.simplefilter(
                "ignore",
                Image.DecompressionBombWarning,
            )
            image = Image.open(source)

        with image:
            if image.format != "PNG" or image.mode != "1":
                raise ValueError(f"Invalid terrain layer format: {name}")

            if image.size != (
                TERRAIN_LAYER_WIDTH,
                TERRAIN_LAYER_HEIGHT,
            ):
                raise ValueError(f"Invalid terrain layer dimensions: {name}")

            resized = image.resize(
                (width, height),
                resample=Image.Resampling.NEAREST,
            )

            return np.asarray(resized, dtype=bool)
