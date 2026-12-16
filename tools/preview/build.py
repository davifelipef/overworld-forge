"""Build the static OverworldForge editor demonstration."""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

ASSETS = ROOT / "src" / "overworld_forge" / "assets"
VIEWER = ASSETS / "viewer"

SOURCE = ROOT / "output"
DESTINATION = SOURCE / "demo"


def main() -> None:
    metadata = SOURCE / "metadata.json"
    tiles = SOURCE / "tiles"

    if not metadata.is_file() or not tiles.is_dir():
        raise SystemExit(
            "Map assets not found. Run overworld-forge preview first."
        )

    if DESTINATION.exists():
        shutil.rmtree(DESTINATION)

    shutil.copytree(VIEWER, DESTINATION)

    data_dir = DESTINATION / "data"
    data_dir.mkdir()

    shutil.copy2(metadata, data_dir / "metadata.json")
    shutil.copytree(tiles, data_dir / "tiles")

    shutil.copy2(
        ASSETS / "ATTRIBUTIONS.md",
        DESTINATION / "ATTRIBUTIONS.md",
    )

    shutil.copy2(
        ROOT / "LICENSE",
        DESTINATION / "LICENSE",
    )

    (DESTINATION / ".nojekyll").touch()

    print(f"Demo successfully built: {DESTINATION}")


if __name__ == "__main__":
    main()