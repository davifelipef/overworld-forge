from pathlib import Path

import geopandas as gpd
import numpy as np
from affine import Affine
from PIL import Image
from rasterio.features import rasterize

SOURCE_PATH = Path("data/raw/gmba/GMBA_Inventory_v2.0_standard_basic.shp")

OUTPUT_PATH = Path("src/overworld_forge/assets/terrain/mountains.png")

WIDTH = 16384
HEIGHT = 8192


def main() -> None:
    print("Building mountain layer")
    print("=" * 60)

    gdf = gpd.read_file(SOURCE_PATH, columns=[])

    if gdf.crs is None:
        raise ValueError("Missing coordinate reference system.")

    if gdf.crs.to_epsg() != 4326:
        gdf = gdf.to_crs("EPSG:4326")

    transform = Affine.translation(-180, 90) @ Affine.scale(360 / WIDTH, -180 / HEIGHT)

    print(f"Source features: {len(gdf):,}")
    print(f"Resolution: {WIDTH} x {HEIGHT}")
    print("Rasterizing mountain regions...")

    mask = rasterize(
        shapes=((geometry, 255) for geometry in gdf.geometry),
        out_shape=(HEIGHT, WIDTH),
        transform=transform,
        fill=0,
        all_touched=False,
        dtype=np.uint8,
    )

    mountain_pixels = np.count_nonzero(mask)
    coverage = mountain_pixels / mask.size * 100

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    image = Image.fromarray(mask).convert(
        "1",
        dither=Image.Dither.NONE,
    )

    image.save(OUTPUT_PATH, format="PNG")

    file_size = OUTPUT_PATH.stat().st_size / 1024**2

    print(f"Mountain pixels: {mountain_pixels:,}")
    print(f"World coverage: {coverage:.4f}%")
    print(f"File size: {file_size:.2f} MiB")
    print(f"Output: {OUTPUT_PATH}")
    print("Mountain layer successfully generated.")


if __name__ == "__main__":
    main()
