"""Inspect the MODIS land cover dataset."""

from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import Resampling

DATA_DIR = Path("data/raw/modis")

files = sorted(DATA_DIR.glob("*.tif"))

if len(files) != 1:
    raise RuntimeError("Expected exactly one MODIS GeoTIFF file.")

path = files[0]

with rasterio.open(path) as dataset:
    print(f"File: {path.name}")
    print(f"File size: {path.stat().st_size / 1024**2:.2f} MiB")
    print(f"Width: {dataset.width}")
    print(f"Height: {dataset.height}")
    print(f"Bands: {dataset.count}")
    print(f"Data types: {dataset.dtypes}")
    print(f"CRS: {dataset.crs}")
    print(f"Bounds: {dataset.bounds}")
    print(f"Resolution: {dataset.res}")
    print(f"NoData: {dataset.nodata}")
    print(f"Transform:\n{dataset.transform}")

    print("\nBand metadata:")
    print(dataset.tags(1))

    print("\nSampling land cover classes...")

    sample = dataset.read(
        1,
        out_shape=(2048, 4096),
        resampling=Resampling.nearest,
    )

    values, counts = np.unique(sample, return_counts=True)

    print("\nClass distribution (sampled):")

    for value, count in zip(values, counts, strict=True):
        percentage = count / sample.size * 100

        print(
            f"Class {value:3d}: "
            f"{count:10,d} pixels "
            f"({percentage:6.2f}%)"
        )