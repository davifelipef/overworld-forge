"""Tests for geographic dataset loading."""

from pathlib import Path

import geopandas as gpd
import pytest
from shapely.geometry import Point

from overworld_forge.config import Dataset
from overworld_forge.geography.loader import (
    get_dataset_path,
    load_dataset,
)


@pytest.fixture
def dataset() -> Dataset:
    return Dataset(
        name="ne_10m_test",
        category="physical",
    )


def test_dataset_path(
    dataset: Dataset,
    tmp_path: Path,
) -> None:
    result = get_dataset_path(dataset, tmp_path)

    assert result == (
        tmp_path / "raw" / "natural_earth" / dataset.name / dataset.filename
    )


def test_missing_dataset(
    dataset: Dataset,
    tmp_path: Path,
) -> None:
    with pytest.raises(FileNotFoundError):
        load_dataset(dataset, tmp_path)


def test_load_dataset(
    dataset: Dataset,
    tmp_path: Path,
) -> None:
    path = get_dataset_path(dataset, tmp_path)
    path.parent.mkdir(parents=True)

    frame = gpd.GeoDataFrame(
        geometry=[Point(0, 0)],
        crs="EPSG:4326",
    )

    frame.to_file(path)

    result = load_dataset(dataset, tmp_path)

    assert len(result) == 1
    assert result.crs.to_epsg() == 4326


def test_normalize_crs(
    dataset: Dataset,
    tmp_path: Path,
) -> None:
    path = get_dataset_path(dataset, tmp_path)
    path.parent.mkdir(parents=True)

    frame = gpd.GeoDataFrame(
        geometry=[Point(0, 0)],
        crs="EPSG:3857",
    )

    frame.to_file(path)

    result = load_dataset(dataset, tmp_path)

    assert result.crs.to_epsg() == 4326
