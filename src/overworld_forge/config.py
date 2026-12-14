"""Global configuration for OverworldForge."""

from dataclasses import dataclass
from pathlib import Path

DEFAULT_DATA_DIR = Path("data")
DEFAULT_OUTPUT_DIR = Path("output")
DEFAULT_OUTPUT_PATH = DEFAULT_OUTPUT_DIR / "world.png"

DEFAULT_WIDTH = 4096
DEFAULT_HEIGHT = 2048

NATURAL_EARTH_BASE_URL = "https://naturalearth.s3.amazonaws.com"

DEFAULT_TILE_SIZE = 256
DEFAULT_TILES_DIR = DEFAULT_OUTPUT_DIR / "tiles"
DEFAULT_METADATA_PATH = DEFAULT_OUTPUT_DIR / "metadata.json"


@dataclass(frozen=True)
class Dataset:
    """Geographic dataset definition."""

    name: str
    category: str
    scale: str = "10m"

    @property
    def url(self) -> str:
        """Return the dataset download URL."""
        return f"{NATURAL_EARTH_BASE_URL}/{self.scale}_{self.category}/{self.name}.zip"

    @property
    def filename(self) -> str:
        """Return the expected shapefile name."""
        return f"{self.name}.shp"


NATURAL_EARTH_DATASETS = (
    Dataset(
        name="ne_10m_land",
        category="physical",
    ),
    Dataset(
        name="ne_10m_lakes",
        category="physical",
    ),
    Dataset(
        name="ne_10m_admin_0_boundary_lines_land",
        category="cultural",
    ),
)
