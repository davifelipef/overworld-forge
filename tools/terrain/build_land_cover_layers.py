"""Build bundled terrain layers from MODIS land cover data."""

from pathlib import Path

import numpy as np
import rasterio
from affine import Affine
from PIL import Image
from rasterio.enums import Resampling
from rasterio.warp import reproject

WIDTH = 16384
HEIGHT = 8192

SOURCE_PATH = Path(
    "data/raw/modis/"
    "lc_mcd12q1v061.t1_c_500m_s_"
    "20210101_20211231_go_epsg.4326_v20230818.tif"
)

OUTPUT_DIR = Path("src/overworld_forge/assets/terrain")

WORLD_TRANSFORM = (
    Affine.translation(-180, 90)
    @ Affine.scale(360 / WIDTH, -180 / HEIGHT)
)

LAYERS = {
    "forests": (1, 2, 3, 4, 5),
    "shrublands": (6, 7),
    "savannas": (8, 9),
    "grasslands": (10,),
    "wetlands": (11,),
    "ice": (15,),
    "barren": (16,),
}


def load_land_cover() -> np.ndarray:
    """Reproject land cover data onto the global terrain grid."""

    grid = np.full((HEIGHT, WIDTH), 255, dtype=np.uint8)

    with rasterio.open(SOURCE_PATH) as source:
        reproject(
            source=rasterio.band(source, 1),
            destination=grid,
            src_transform=source.transform,
            src_crs=source.crs,
            dst_transform=WORLD_TRANSFORM,
            dst_crs="EPSG:4326",
            dst_nodata=255,
            resampling=Resampling.nearest,
            num_threads=2,
            warp_mem_limit=128,
        )

    return grid


def save_layer(
    grid: np.ndarray,
    name: str,
    classes: tuple[int, ...],
) -> None:
    """Extract and save a binary terrain mask."""

    mask = np.isin(grid, classes)

    image = Image.fromarray(mask)

    output_path = OUTPUT_DIR / f"{name}.png"

    image.save(
        output_path,
        format="PNG",
        compress_level=9,
    )

    pixel_count = np.count_nonzero(mask)
    percentage = pixel_count / mask.size * 100
    size_mib = output_path.stat().st_size / 1024**2

    print(f"\nLayer: {name}")
    print(f"Classes: {classes}")
    print(f"Dimensions: {image.width} x {image.height}")
    print(f"Image mode: {image.mode}")
    print(f"Pixels: {pixel_count:,}")
    print(f"Coverage: {percentage:.4f}%")
    print(f"File size: {size_mib:.2f} MiB")


def main() -> None:
    """Generate all supported land cover layers."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading and reprojecting MODIS land cover...")
    grid = load_land_cover()

    print(f"Grid dimensions: {WIDTH} x {HEIGHT}")
    print(f"Grid size: {grid.nbytes / 1024**2:.2f} MiB")

    for name, classes in LAYERS.items():
        save_layer(grid, name, classes)

    print("\nAll land cover layers generated successfully.")


if __name__ == "__main__":
    main()