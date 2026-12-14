"""Tests for geographic dataset management."""

from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import pytest

from overworld_forge.config import Dataset
from overworld_forge.geography.downloader import (
    REQUIRED_EXTENSIONS,
    download_dataset,
    extract_archive,
    is_dataset_available,
)


@pytest.fixture
def dataset() -> Dataset:
    return Dataset(
        name="ne_10m_test",
        category="physical",
    )


def create_archive(dataset: Dataset) -> BytesIO:
    buffer = BytesIO()

    with ZipFile(buffer, "w") as archive:
        for extension in REQUIRED_EXTENSIONS:
            archive.writestr(
                f"{dataset.name}{extension}",
                "test content",
            )

    buffer.seek(0)
    return buffer


def test_dataset_url(dataset: Dataset) -> None:
    assert dataset.url == (
        "https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_test.zip"
    )


def test_missing_dataset(
    dataset: Dataset,
    tmp_path: Path,
) -> None:
    assert not is_dataset_available(dataset, tmp_path)


def test_download_dataset(
    dataset: Dataset,
    tmp_path: Path,
) -> None:
    with patch(
        "overworld_forge.geography.downloader.urlopen",
        return_value=create_archive(dataset),
    ) as mocked_request:
        result = download_dataset(dataset, tmp_path)

    assert result.is_file()
    assert result.name == dataset.filename
    assert is_dataset_available(dataset, result.parent)
    mocked_request.assert_called_once()


def test_cached_dataset(
    dataset: Dataset,
    tmp_path: Path,
) -> None:
    destination = tmp_path / dataset.name
    destination.mkdir()

    for extension in REQUIRED_EXTENSIONS:
        (destination / f"{dataset.name}{extension}").touch()

    with patch("overworld_forge.geography.downloader.urlopen") as mocked_request:
        result = download_dataset(dataset, tmp_path)

    assert result.is_file()
    mocked_request.assert_not_called()


def test_force_download(
    dataset: Dataset,
    tmp_path: Path,
) -> None:
    destination = tmp_path / dataset.name
    destination.mkdir()

    for extension in REQUIRED_EXTENSIONS:
        (destination / f"{dataset.name}{extension}").touch()

    with patch(
        "overworld_forge.geography.downloader.urlopen",
        return_value=create_archive(dataset),
    ) as mocked_request:
        result = download_dataset(
            dataset,
            tmp_path,
            force=True,
        )

    assert result.is_file()
    mocked_request.assert_called_once()


def test_incomplete_dataset(
    dataset: Dataset,
    tmp_path: Path,
) -> None:
    buffer = BytesIO()

    with ZipFile(buffer, "w") as archive:
        archive.writestr(dataset.filename, "test content")

    buffer.seek(0)

    with (
        patch(
            "overworld_forge.geography.downloader.urlopen",
            return_value=buffer,
        ),
        pytest.raises(ValueError, match="Incomplete"),
    ):
        download_dataset(dataset, tmp_path)

    assert not (tmp_path / dataset.name).exists()


def test_unsafe_archive(tmp_path: Path) -> None:
    archive_path = tmp_path / "unsafe.zip"

    with ZipFile(archive_path, "w") as archive:
        archive.writestr("../unsafe.txt", "unsafe content")

    with pytest.raises(ValueError, match="Unsafe"):
        extract_archive(
            archive_path,
            tmp_path / "extracted",
        )

    assert not (tmp_path / "unsafe.txt").exists()
