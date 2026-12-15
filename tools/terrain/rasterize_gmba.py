from pathlib import Path

import geopandas as gpd
import numpy as np
from affine import Affine
from PIL import Image
from rasterio.features import rasterize

SOURCE_DIR = Path("output/experiments/gmba")
WORLD_PATH = Path("output/world.png")

WIDTH = 4096
HEIGHT = 2048

DATASETS = (
    "original",
    "001",
    "005",
    "010",
)

LAND_COLOR = (142, 175, 105)
MOUNTAIN_COLOR = (140, 120, 101)

TRANSFORM = Affine.translation(-180, 90) @ Affine.scale(360 / WIDTH, -180 / HEIGHT)


def rasterize_mountains(
    gdf: gpd.GeoDataFrame,
) -> np.ndarray:
    return rasterize(
        shapes=((geometry, 1) for geometry in gdf.geometry),
        out_shape=(HEIGHT, WIDTH),
        transform=TRANSFORM,
        fill=0,
        all_touched=False,
        dtype=np.uint8,
    ).astype(bool)


def render_mountains(
    world: np.ndarray,
    mountains: np.ndarray,
    output_path: Path,
) -> None:
    result = world.copy()

    land = np.all(world == LAND_COLOR, axis=-1)

    result[mountains & land] = MOUNTAIN_COLOR

    Image.fromarray(result).save(output_path)


def main() -> None:
    with Image.open(WORLD_PATH) as image:
        world = np.array(image.convert("RGB"))

    if world.shape != (HEIGHT, WIDTH, 3):
        raise ValueError("World map dimensions do not match.")

    reference = None

    print("GMBA Rasterization")
    print("=" * 60)

    for name in DATASETS:
        source_path = SOURCE_DIR / f"mountains_{name}.geojson"

        gdf = gpd.read_file(source_path)

        mountains = rasterize_mountains(gdf)

        mountain_pixels = int(mountains.sum())

        if reference is None:
            reference = mountains.copy()

        added = int(np.count_nonzero(mountains & ~reference))

        removed = int(np.count_nonzero(reference & ~mountains))

        changed = added + removed

        difference = changed / mountains.size * 100

        relative_difference = changed / np.count_nonzero(reference) * 100

        intersection = np.count_nonzero(mountains & reference)

        union = np.count_nonzero(mountains | reference)

        iou = intersection / union * 100

        output_path = SOURCE_DIR / f"world_{name}.png"

        render_mountains(
            world,
            mountains,
            output_path,
        )

        print(f"\nDataset: {name}")
        print(f"Mountain pixels: {mountain_pixels:,}")
        print(f"Added pixels: {added:,}")
        print(f"Removed pixels: {removed:,}")
        print(f"Changed pixels: {changed:,}")
        print(f"World difference: {difference:.4f}%")
        print(f"Relative difference: {relative_difference:.4f}%")
        print(f"Intersection over Union: {iou:.4f}%")
        print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
