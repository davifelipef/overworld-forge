from pathlib import Path

import geopandas as gpd
import shapely

SOURCE_PATH = Path("data/raw/gmba/GMBA_Inventory_v2.0_standard_basic.shp")

OUTPUT_DIR = Path("output/experiments/gmba")

COLUMNS = {
    "GMBA_V2_ID": "id",
    "MapName": "name",
    "Feature": "feature",
    "Elev_Low": "elevation_min",
    "Elev_High": "elevation_max",
    "Area": "area",
}

TOLERANCES = {
    "original": 0.0,
    "001": 0.001,
    "005": 0.005,
    "010": 0.010,
}


def count_coordinates(gdf: gpd.GeoDataFrame) -> int:
    return int(shapely.get_num_coordinates(gdf.geometry.array).sum())


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    gdf = gpd.read_file(SOURCE_PATH)

    gdf = gdf[[*COLUMNS.keys(), "geometry"]].rename(columns=COLUMNS)

    if gdf.crs is None:
        raise ValueError("Missing coordinate reference system.")

    if gdf.crs.to_epsg() != 4326:
        gdf = gdf.to_crs("EPSG:4326")

    original_coordinates = count_coordinates(gdf)

    print("GMBA Dataset Preparation")
    print("=" * 60)

    print(f"Original features: {len(gdf):,}")
    print(f"Original coordinates: {original_coordinates:,}")

    for name, tolerance in TOLERANCES.items():
        result = gdf.copy()

        if tolerance > 0:
            result.geometry = result.geometry.simplify(
                tolerance=tolerance,
                preserve_topology=True,
            )

        coordinates = count_coordinates(result)

        reduction = (1 - coordinates / original_coordinates) * 100

        output_path = OUTPUT_DIR / f"mountains_{name}.geojson"

        result.to_file(
            output_path,
            driver="GeoJSON",
            index=False,
        )

        size = output_path.stat().st_size / 1024**2

        print(f"\nDataset: {name}")
        print(f"Tolerance: {tolerance}")
        print(f"Features: {len(result):,}")
        print(f"Coordinates: {coordinates:,}")
        print(f"Coordinate reduction: {reduction:.2f}%")
        print(f"Valid: {result.geometry.is_valid.sum():,}")
        print(f"Empty: {result.geometry.is_empty.sum():,}")
        print(f"File size: {size:.2f} MiB")
        print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
