"""Automatic map preparation for the preview server."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import typer

from overworld_forge import __version__
from overworld_forge.build import export_world, generate_world
from overworld_forge.cache import (
    build_signature,
    hash_file,
    load_build_state,
    save_build_state,
)
from overworld_forge.config import (
    DEFAULT_DATA_DIR,
    DEFAULT_HEIGHT,
    DEFAULT_TILE_SIZE,
    DEFAULT_WIDTH,
)

PACKAGE_DIR = Path(__file__).resolve().parent


def get_generation_files(data_dir: Path) -> list[Path]:
    """Collect files that influence world map generation."""
    files = [
        PACKAGE_DIR / "config.py",
        PACKAGE_DIR / "build.py",
    ]

    for directory in ("geography", "rendering"):
        files.extend((PACKAGE_DIR / directory).rglob("*.py"))

    files.extend((PACKAGE_DIR / "assets" / "terrain").glob("*.png"))

    natural_earth_dir = data_dir / "raw" / "natural_earth"

    if natural_earth_dir.exists():
        files.extend(
            path
            for path in natural_earth_dir.rglob("*")
            if path.is_file()
            and path.suffix.lower()
            in {
                ".shp",
                ".shx",
                ".dbf",
                ".prj",
                ".cpg",
            }
        )

    return files


def get_export_files() -> list[Path]:
    """Collect files that influence tile export."""
    return [
        PACKAGE_DIR / "build.py",
        *(PACKAGE_DIR / "export").rglob("*.py"),
    ]


def tiles_are_complete(output_dir: Path) -> bool:
    """Check whether all expected tiles and metadata exist."""
    metadata_path = output_dir / "metadata.json"
    tiles_dir = output_dir / "tiles"

    if not metadata_path.is_file() or not tiles_dir.is_dir():
        return False

    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

        levels = metadata["levels"]

        if not levels:
            return False

        for level in levels:
            zoom = level["zoom"]
            columns = level["columns"]
            rows = level["rows"]

            if columns <= 0 or rows <= 0:
                return False

            for x in range(columns):
                for y in range(rows):
                    tile = tiles_dir / str(zoom) / str(x) / f"{y}.png"

                    if not tile.is_file():
                        return False

    except (OSError, ValueError, KeyError, TypeError):
        return False

    return True


def rebuild_tiles(
    map_path: Path,
    output_dir: Path,
    tile_size: int,
) -> None:
    """Export new tiles before replacing the previous export."""
    with TemporaryDirectory(
        prefix=".preview-build-",
        dir=output_dir,
    ) as temporary_dir:
        staging = Path(temporary_dir)

        export_world(
            input_path=map_path,
            output_dir=staging,
            tile_size=tile_size,
        )

        names = ("tiles", "metadata.json")
        backed_up = []
        installed = []

        try:
            for name in names:
                current = output_dir / name
                backup = staging / f"previous-{name}"

                if current.exists():
                    current.rename(backup)
                    backed_up.append(name)

            for name in names:
                source = staging / name
                destination = output_dir / name

                source.rename(destination)
                installed.append(name)

        except OSError:
            for name in reversed(installed):
                (output_dir / name).rename(staging / name)

            for name in reversed(backed_up):
                backup = staging / f"previous-{name}"
                backup.rename(output_dir / name)

            raise


def prepare_preview(
    output_dir: Path,
    data_dir: Path = DEFAULT_DATA_DIR,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
    tile_size: int = DEFAULT_TILE_SIZE,
    force: bool = False,
) -> None:
    """Generate or reuse the map and its exported tiles."""
    output_dir.mkdir(parents=True, exist_ok=True)

    map_path = output_dir / "world.png"

    typer.echo("Checking map build state...")

    state = load_build_state(output_dir)

    generation_signature = build_signature(
        get_generation_files(data_dir),
        {
            "version": __version__,
            "width": width,
            "height": height,
        },
    )

    regenerate_map = (
        force
        or not map_path.is_file()
        or state.get("generation_signature") != generation_signature
    )

    if regenerate_map:
        typer.echo("World map requires regeneration.")

        temporary_map = output_dir / ".world-building.png"

        try:
            generate_world(
                width=width,
                height=height,
                data_dir=data_dir,
                output=temporary_map,
            )

            temporary_map.replace(map_path)

        finally:
            temporary_map.unlink(missing_ok=True)

    else:
        typer.echo("World map is up to date.")

    export_signature = build_signature(
        get_export_files(),
        {
            "version": __version__,
            "map_hash": hash_file(map_path),
            "tile_size": tile_size,
        },
    )

    regenerate_tiles = (
        force
        or regenerate_map
        or state.get("export_signature") != export_signature
        or not tiles_are_complete(output_dir)
    )

    if regenerate_tiles:
        typer.echo("Map tiles require regeneration.")

        rebuild_tiles(
            map_path=map_path,
            output_dir=output_dir,
            tile_size=tile_size,
        )

    else:
        typer.echo("Map tiles are up to date.")

    if regenerate_map or regenerate_tiles:
        save_build_state(
            output_dir,
            {
                "generation_signature": generation_signature,
                "export_signature": export_signature,
            },
        )

        typer.echo("Build state saved.")
