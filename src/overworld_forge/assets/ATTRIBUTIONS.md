# Geographic Data Attributions

## Mountain Terrain Layer

- **Source:** GMBA Mountain Inventory v2.0
- **Dataset:** Standard Basic
- **Provider:** Global Mountain Biodiversity Assessment (GMBA)
- **Website:** https://www.earthenv.org/mountains
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0)
- **License URL:** https://creativecommons.org/licenses/by/4.0/

### References

**Publication**

Snethlage et al. (2022).
A hierarchical inventory of the world's mountains
for global comparative mountain science.
Scientific Data, 9, 149.
https://doi.org/10.1038/s41597-022-01256-y

**Dataset**

Snethlage et al. (2022).
GMBA Mountain Inventory v2.
GMBA-EarthEnv.
https://doi.org/10.48601/earthenv-t9k2-1407

### Modifications

The original vector dataset was converted into a binary raster
mask using the following specifications:

- Resolution: 16384 × 8192 pixels
- Coordinate reference system: EPSG:4326
- Projection: Equirectangular
- Format: 1-bit PNG
- Geographic bounds: -180°, -90°, 180°, 90°

All original descriptive attributes were removed.
No geometric simplification was applied before rasterization.

The resulting mountain terrain layer is a derivative of the
original GMBA dataset and is distributed under CC BY 4.0.
