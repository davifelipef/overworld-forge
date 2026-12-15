"""Build the Antarctic terrain layer from Bedmap3 datasets."""

from pathlib import Path

import numpy as np
import rasterio
from affine import Affine
from PIL import Image
from rasterio.enums import Resampling
from rasterio.warp import reproject

DATA_DIR = Path("data/raw/bedmap3")
MASK_PATH = DATA_DIR / "bm3_masks.tif"
SURFACE_PATH = DATA_DIR / "bm3_surface.tif"

OUTPUT_PATH = Path("src/overworld_forge/assets/terrain/antarctica.png")

WIDTH = 16384
HEIGHT = 8192

DOWNSAMPLE_FACTOR = 4
RELIEF_RADIUS = 5
RELIEF_THRESHOLD = 500

NO_DATA = 0
ANTARCTIC_ICE = 1
ANTARCTIC_SHELF = 2
ANTARCTIC_MOUNTAIN = 3
ANTARCTIC_ROCK = 4

CLASS_NAMES = {
    ANTARCTIC_ICE: "Antarctic Ice",
    ANTARCTIC_SHELF: "Antarctic Ice Shelf",
    ANTARCTIC_MOUNTAIN: "Antarctic Mountain",
    ANTARCTIC_ROCK: "Antarctic Rock",
}


def calculate_local_relief(
    elevation: np.ndarray,
    valid: np.ndarray,
) -> np.ndarray:
    """Estimate local elevation variation in polar coordinates."""
    minimum = np.where(valid, elevation, np.inf)
    maximum = np.where(valid, elevation, -np.inf)

    for axis in (0, 1):
        padding = [(0, 0), (0, 0)]
        padding[axis] = (RELIEF_RADIUS, RELIEF_RADIUS)

        padded_min = np.pad(
            minimum,
            padding,
            constant_values=np.inf,
        )

        padded_max = np.pad(
            maximum,
            padding,
            constant_values=-np.inf,
        )

        for offset in range(2 * RELIEF_RADIUS + 1):
            slices = [slice(None), slice(None)]

            slices[axis] = slice(
                offset,
                offset + elevation.shape[axis],
            )

            region = tuple(slices)

            np.minimum(
                minimum,
                padded_min[region],
                out=minimum,
            )

            np.maximum(
                maximum,
                padded_max[region],
                out=maximum,
            )

    relief = np.zeros(elevation.shape, dtype=np.float32)

    np.subtract(
        maximum,
        minimum,
        out=relief,
        where=valid,
    )

    return relief


def main() -> None:
    """Generate the bundled Antarctic terrain layer."""
    print("Reading Bedmap3 datasets...")

    with (
        rasterio.open(MASK_PATH) as mask_source,
        rasterio.open(SURFACE_PATH) as surface_source,
    ):
        if (
            mask_source.shape != surface_source.shape
            or mask_source.crs != surface_source.crs
            or mask_source.transform != surface_source.transform
        ):
            raise ValueError("Bedmap3 datasets are not aligned.")

        height = mask_source.height // DOWNSAMPLE_FACTOR
        width = mask_source.width // DOWNSAMPLE_FACTOR

        shape = (height, width)

        mask = mask_source.read(
            1,
            out_shape=shape,
            resampling=Resampling.nearest,
        )

        elevation = surface_source.read(
            1,
            out_shape=shape,
            resampling=Resampling.nearest,
        ).astype(np.float32)

        source_transform = mask_source.transform * Affine.scale(
            mask_source.width / width,
            mask_source.height / height,
        )

        source_crs = mask_source.crs

        valid = (
            (elevation != surface_source.nodata)
            & np.isfinite(elevation)
            & ((mask == 1) | (mask == 4))
        )

    print(f"Intermediate grid: {width} x {height}")

    print("Calculating local relief...")

    relief = calculate_local_relief(elevation, valid)

    print("Classifying Antarctic terrain...")

    terrain = np.zeros(shape, dtype=np.uint8)

    terrain[mask == 1] = ANTARCTIC_ICE
    terrain[(mask == 2) | (mask == 3)] = ANTARCTIC_SHELF
    terrain[mask == 4] = ANTARCTIC_ROCK

    mountains = (mask == 1) & valid & (relief >= RELIEF_THRESHOLD)

    terrain[mountains] = ANTARCTIC_MOUNTAIN

    del mask, elevation, relief, valid, mountains

    print("Reprojecting to the global geographic grid...")

    destination = np.zeros(
        (HEIGHT, WIDTH),
        dtype=np.uint8,
    )

    destination_transform = Affine.translation(-180, 90) @ Affine.scale(
        360 / WIDTH, -180 / HEIGHT
    )

    reproject(
        source=terrain,
        destination=destination,
        src_transform=source_transform,
        src_crs=source_crs,
        src_nodata=NO_DATA,
        dst_transform=destination_transform,
        dst_crs="EPSG:4326",
        dst_nodata=NO_DATA,
        resampling=Resampling.nearest,
        num_threads=2,
        warp_mem_limit=128,
    )

    print("\nAntarctic terrain distribution:")

    for value, name in CLASS_NAMES.items():
        count = np.count_nonzero(destination == value)
        print(f"  {name}: {count:,} pixels")

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("\nSaving Antarctic terrain layer...")

    image = Image.fromarray(destination)

    image.save(
        OUTPUT_PATH,
        format="PNG",
        compress_level=9,
    )

    size = OUTPUT_PATH.stat().st_size / 1024**2

    print(f"Output: {OUTPUT_PATH}")
    print(f"Dimensions: {WIDTH} x {HEIGHT}")
    print(f"Image mode: {image.mode}")
    print(f"File size: {size:.2f} MiB")
    print("Done.")


if __name__ == "__main__":
    main()
