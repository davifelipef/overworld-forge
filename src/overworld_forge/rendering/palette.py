"""Color palettes for geographic map rendering."""

from overworld_forge.geography.rasterizer import Terrain

RGBColor = tuple[int, int, int]

DEFAULT_PALETTE: dict[Terrain, RGBColor] = {
    Terrain.OCEAN: (37, 75, 128),
    Terrain.LAND: (142, 175, 105),
    Terrain.LAKE: (84, 143, 189),
    Terrain.BORDER: (75, 94, 60),
    Terrain.MOUNTAIN: (140, 120, 101),
}
