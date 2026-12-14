"""Download and manage Natural Earth datasets."""

import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

from overworld_forge.config import (
    DEFAULT_DATA_DIR,
    NATURAL_EARTH_DATASETS,
    Dataset,
)

REQUIRED_EXTENSIONS = (".shp", ".shx", ".dbf", ".prj")


def is_dataset_available(
    dataset: Dataset,
    directory: Path,
) -> bool:
    """Check whether the required shapefile components exist."""
    return all(
        (directory / f"{dataset.name}{extension}").is_file()
        for extension in REQUIRED_EXTENSIONS
    )


def extract_archive(
    archive_path: Path,
    destination: Path,
) -> None:
    """Safely extract a ZIP archive."""
    destination.mkdir(parents=True, exist_ok=True)
    root = destination.resolve()

    with ZipFile(archive_path) as archive:
        for member in archive.infolist():
            target = (root / member.filename).resolve()

            if not target.is_relative_to(root):
                raise ValueError(f"Unsafe archive member: {member.filename}")

        archive.extractall(root)


def download_dataset(
    dataset: Dataset,
    directory: Path,
    *,
    force: bool = False,
) -> Path:
    """Download and extract a geographic dataset."""
    destination = directory / dataset.name
    shapefile = destination / dataset.filename

    if not force and is_dataset_available(dataset, destination):
        return shapefile

    directory.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(dir=directory) as temporary:
        temporary_path = Path(temporary)
        archive_path = temporary_path / f"{dataset.name}.zip"
        extracted_path = temporary_path / "extracted"

        with (
            urlopen(dataset.url, timeout=120) as response,
            archive_path.open("wb") as output,
        ):
            shutil.copyfileobj(response, output)

        extract_archive(archive_path, extracted_path)

        if not is_dataset_available(dataset, extracted_path):
            raise ValueError(f"Incomplete geographic dataset: {dataset.name}")

        if destination.exists():
            shutil.rmtree(destination)

        shutil.move(str(extracted_path), str(destination))

    return shapefile


def download_all(
    data_dir: Path = DEFAULT_DATA_DIR,
    *,
    force: bool = False,
) -> list[Path]:
    """Download all required Natural Earth datasets."""
    directory = data_dir / "raw" / "natural_earth"

    return [
        download_dataset(dataset, directory, force=force)
        for dataset in NATURAL_EARTH_DATASETS
    ]
