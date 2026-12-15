"""Inspect Bedmap3 raster datasets."""

from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import Resampling

DATA_DIR = Path("data/raw/bedmap3")
SAMPLE_SIZE = 2048


def inspect_raster(path: Path) -> None:
    """Inspect raster metadata and sampled values."""
    print(f"\n{'=' * 60}")
    print(f"File: {path.name}")
    print(f"{'=' * 60}")

    print(f"File size: {path.stat().st_size / 1024**2:.2f} MiB")

    with rasterio.open(path) as source:
        print(f"Width: {source.width}")
        print(f"Height: {source.height}")
        print(f"Bands: {source.count}")
        print(f"Data types: {source.dtypes}")
        print(f"CRS: {source.crs}")
        print(f"Bounds: {source.bounds}")
        print(f"Resolution: {source.res}")
        print(f"NoData: {source.nodata}")
        print(f"Metadata: {source.tags()}")
        print(f"Band metadata: {source.tags(1)}")

        sample = source.read(
            1,
            out_shape=(SAMPLE_SIZE, SAMPLE_SIZE),
            resampling=Resampling.nearest,
            masked=True,
        )

        values = sample.compressed()
        values = values[np.isfinite(values)]

        if values.size == 0:
            print("No valid sampled values.")
            return

        print(f"Sample minimum: {values.min()}")
        print(f"Sample maximum: {values.max()}")

        if "mask" in path.stem.lower():
            classes, counts = np.unique(
                values,
                return_counts=True,
            )

            print("\nSampled mask classes:")

            for value, count in zip(classes, counts, strict=True):
                percentage = count / values.size * 100

                print(f"  Class {value}: {count:,} pixels ({percentage:.4f}%)")
        else:
            print("\nSampled elevation percentiles:")

            for percentile in (0, 25, 50, 75, 90, 95, 99, 100):
                value = np.percentile(values, percentile)
                print(f"  P{percentile}: {value:.2f}")


def main() -> None:
    """Inspect all Bedmap3 GeoTIFF files."""
    paths = sorted(DATA_DIR.glob("*.tif"))

    if not paths:
        raise FileNotFoundError(f"No GeoTIFF files found in {DATA_DIR}")

    for path in paths:
        inspect_raster(path)


if __name__ == "__main__":
    main()
