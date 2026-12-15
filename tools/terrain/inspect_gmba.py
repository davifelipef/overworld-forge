from pathlib import Path

import geopandas as gpd

SOURCE_PATH = Path("data/raw/gmba/GMBA_Inventory_v2.0_standard_basic.shp")


def main() -> None:
    gdf = gpd.read_file(SOURCE_PATH)

    print("GMBA Mountain Inventory")
    print("=" * 60)

    print(f"Features: {len(gdf):,}")
    print(f"CRS: {gdf.crs}")
    print(f"Bounds: {gdf.total_bounds}")
    print(f"Valid geometries: {gdf.geometry.is_valid.sum():,}")
    print(f"Empty geometries: {gdf.geometry.is_empty.sum():,}")

    print("\nGeometry types:")
    print(gdf.geometry.geom_type.value_counts())

    print("\nAttributes:")

    for column in gdf.columns:
        print(f"  {column}: {gdf[column].dtype}")

    print("\nFirst feature attributes:")
    print(gdf.drop(columns="geometry").iloc[0].to_string())

    print("\nMemory usage:")
    memory = gdf.memory_usage(deep=True).sum()
    print(f"DataFrame: {memory / 1024**2:.2f} MiB")


if __name__ == "__main__":
    main()
