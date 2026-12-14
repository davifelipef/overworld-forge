"""Load and normalize geographic datasets."""

from pathlib import Path

import geopandas as gpd

from overworld_forge.config import (
    DEFAULT_DATA_DIR,
    NATURAL_EARTH_DATASETS,
    Dataset,
)

GEOGRAPHIC_CRS = "EPSG:4326"


def get_dataset_path(
    dataset: Dataset,
    data_dir: Path = DEFAULT_DATA_DIR,
) -> Path:
    """Return the local shapefile path."""
    return data_dir / "raw" / "natural_earth" / dataset.name / dataset.filename


def load_dataset(
    dataset: Dataset,
    data_dir: Path = DEFAULT_DATA_DIR,
) -> gpd.GeoDataFrame:
    """Load a dataset and normalize its geographic coordinates."""
    path = get_dataset_path(dataset, data_dir)

    if not path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {path}. Run 'overworld-forge download' first."
        )

    frame = gpd.read_file(path)

    if frame.crs is None:
        raise ValueError(f"Dataset has no coordinate reference system: {dataset.name}")

    frame = frame.to_crs(GEOGRAPHIC_CRS)

    frame = frame[frame.geometry.notna() & ~frame.geometry.is_empty].copy()

    frame.geometry = frame.geometry.make_valid()

    return frame


def load_all(
    data_dir: Path = DEFAULT_DATA_DIR,
) -> dict[str, gpd.GeoDataFrame]:
    """Load all required geographic datasets."""
    return {
        dataset.name: load_dataset(dataset, data_dir)
        for dataset in NATURAL_EARTH_DATASETS
    }
