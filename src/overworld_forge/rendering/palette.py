"""Default color palette for geographic terrain."""

from overworld_forge.geography.rasterizer import Terrain

RGBColor = tuple[int, int, int]

DEFAULT_PALETTE: dict[Terrain, RGBColor] = {
    Terrain.OCEAN: (37, 75, 128),
    Terrain.LAND: (142, 175, 105),
    Terrain.LAKE: (84, 143, 189),
    Terrain.BORDER: (75, 94, 60),
    Terrain.MOUNTAIN: (140, 120, 101),
    Terrain.FOREST: (56, 119, 71),
    Terrain.SHRUBLAND: (135, 145, 93),
    Terrain.SAVANNA: (184, 172, 96),
    Terrain.GRASSLAND: (181, 201, 137),
    Terrain.WETLAND: (84, 142, 135),
    Terrain.ICE: (225, 234, 240),
    Terrain.BARREN: (216, 180, 120),
}
