from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from overworld_forge.config import DEFAULT_TILE_SIZE


@dataclass(frozen=True)
class TilePyramid:
    """Configuration for an equirectangular map tile pyramid."""

    max_zoom: int
    tile_size: int = DEFAULT_TILE_SIZE

    def __post_init__(self) -> None:
        if self.max_zoom < 0:
            raise ValueError("Maximum zoom cannot be negative.")

        if self.tile_size <= 0:
            raise ValueError("Tile size must be positive.")

        if self.tile_size & (self.tile_size - 1):
            raise ValueError("Tile size must be a power of two.")

    def validate_zoom(self, zoom: int) -> None:
        if not 0 <= zoom <= self.max_zoom:
            raise ValueError(f"Zoom must be between 0 and {self.max_zoom}.")

    def columns(self, zoom: int) -> int:
        self.validate_zoom(zoom)
        return 2 ** (zoom + 1)

    def rows(self, zoom: int) -> int:
        self.validate_zoom(zoom)
        return 2**zoom

    def dimensions(self, zoom: int) -> tuple[int, int]:
        return (
            self.columns(zoom) * self.tile_size,
            self.rows(zoom) * self.tile_size,
        )

    def tile_count(self, zoom: int) -> int:
        return self.columns(zoom) * self.rows(zoom)

    @property
    def total_tiles(self) -> int:
        return sum(self.tile_count(zoom) for zoom in range(self.max_zoom + 1))


def calculate_max_zoom(
    width: int,
    height: int,
    tile_size: int = DEFAULT_TILE_SIZE,
) -> int:
    """Calculate the highest native zoom level for a world map."""

    if width <= 0 or height <= 0:
        raise ValueError("Image dimensions must be positive.")

    if width != height * 2:
        raise ValueError("World maps must have a 2:1 aspect ratio.")

    TilePyramid(max_zoom=0, tile_size=tile_size)

    if height < tile_size:
        raise ValueError("Image height cannot be smaller than tile size.")

    return (height // tile_size).bit_length() - 1


def render_zoom_level(
    image: Image.Image,
    pyramid: TilePyramid,
    zoom: int,
) -> Image.Image:
    """Render a map image at the requested zoom level."""

    dimensions = pyramid.dimensions(zoom)

    if image.width != image.height * 2:
        raise ValueError("World maps must have a 2:1 aspect ratio.")

    if dimensions[0] > image.width or dimensions[1] > image.height:
        raise ValueError("Zoom level exceeds native image resolution.")

    if image.size == dimensions:
        return image.copy()

    return image.resize(
        dimensions,
        resample=Image.Resampling.NEAREST,
    )


def export_zoom_level(
    image: Image.Image,
    pyramid: TilePyramid,
    zoom: int,
    output_dir: Path,
) -> int:
    """Export all PNG tiles for a single zoom level."""

    tile_size = pyramid.tile_size
    exported_tiles = 0

    with render_zoom_level(image, pyramid, zoom) as level_image:
        for x in range(pyramid.columns(zoom)):
            column_dir = output_dir / str(zoom) / str(x)
            column_dir.mkdir(parents=True, exist_ok=True)

            for y in range(pyramid.rows(zoom)):
                left = x * tile_size
                upper = y * tile_size

                bounds = (
                    left,
                    upper,
                    left + tile_size,
                    upper + tile_size,
                )

                tile_path = column_dir / f"{y}.png"

                with level_image.crop(bounds) as tile:
                    tile.save(tile_path, format="PNG")

                exported_tiles += 1

    return exported_tiles


def export_tile_pyramid(
    image: Image.Image,
    pyramid: TilePyramid,
    output_dir: Path,
) -> int:
    """Export all zoom levels of a map tile pyramid."""

    native_max_zoom = calculate_max_zoom(
        image.width,
        image.height,
        pyramid.tile_size,
    )

    if pyramid.max_zoom > native_max_zoom:
        raise ValueError(f"Maximum native zoom is {native_max_zoom}.")

    exported_tiles = 0

    for zoom in range(pyramid.max_zoom + 1):
        exported_tiles += export_zoom_level(
            image=image,
            pyramid=pyramid,
            zoom=zoom,
            output_dir=output_dir,
        )

    return exported_tiles
