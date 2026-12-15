import gzip
import shutil
from pathlib import Path

import geopandas as gpd

SOURCE_DIR = Path("output/experiments/gmba")

DATASETS = (
    "original",
    "001",
    "005",
    "010",
)

PRECISIONS = (5, 4, 3)


def main() -> None:
    print("GMBA Coordinate Precision")
    print("=" * 60)

    for name in DATASETS:
        source = SOURCE_DIR / f"mountains_{name}.geojson"

        gdf = gpd.read_file(source)

        for precision in PRECISIONS:
            destination = SOURCE_DIR / (f"mountains_{name}_p{precision}.geojson")

            gdf.to_file(
                destination,
                driver="GeoJSON",
                engine="pyogrio",
                index=False,
                layer_options={
                    "COORDINATE_PRECISION": str(precision),
                },
            )

            compressed = destination.with_suffix(".geojson.gz")

            with (
                destination.open("rb") as input_file,
                gzip.open(
                    compressed,
                    "wb",
                    compresslevel=9,
                ) as output_file,
            ):
                shutil.copyfileobj(input_file, output_file)

            result = gpd.read_file(destination)

            size = destination.stat().st_size / 1024**2
            gzip_size = compressed.stat().st_size / 1024**2

            print(f"\nDataset: {name}")
            print(f"Decimal places: {precision}")
            print(f"Features: {len(result):,}")
            print(f"Valid: {result.geometry.is_valid.sum():,}")
            print(f"Empty: {result.geometry.is_empty.sum():,}")
            print(f"GeoJSON: {size:.2f} MiB")
            print(f"GZIP: {gzip_size:.2f} MiB")


if __name__ == "__main__":
    main()
