from pathlib import Path

import numpy as np
import rasterio
from PIL import Image
from rasterio.enums import Resampling

SOURCE_PATH = Path("data/raw/natural_earth/hypsometric/HYP_HR.tif")

OUTPUT_PATH = Path("output/experiments/hypsometric.png")

WIDTH = 4096
HEIGHT = 2048


def main() -> None:
    with rasterio.open(SOURCE_PATH) as dataset:
        data = dataset.read(
            indexes=(1, 2, 3),
            out_shape=(3, HEIGHT, WIDTH),
            resampling=Resampling.nearest,
        )

    rgb = np.moveaxis(data, 0, -1)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    image = Image.fromarray(rgb)
    image.save(OUTPUT_PATH, format="PNG")

    print(f"Resolution: {WIDTH} x {HEIGHT}")
    print(f"Data type: {rgb.dtype}")
    print(f"Array size: {rgb.nbytes / 1024**2:.2f} MiB")
    print(f"PNG size: {OUTPUT_PATH.stat().st_size / 1024**2:.2f} MiB")
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
