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

## MODIS Land Cover

### Source

- Dataset: MODIS MCD12Q1 Land Cover and Land Use Time Series
  Global Mosaics 2001-2022 (500 m)
- Author: Rolf Simoes
- Version: v20230818
- Publication year: 2023
- Publisher: Zenodo
- DOI: https://doi.org/10.5281/zenodo.8338928
- License: Creative Commons Attribution-ShareAlike 4.0 International
- License URL: https://creativecommons.org/licenses/by-sa/4.0/

### Source file

- Filename:
  lc_mcd12q1v061.t1_c_500m_s_20210101_20211231_go_epsg.4326_v20230818.tif
- Reference year: 2021
- Classification: IGBP (Type 1)
- MD5: 862010ec14d621333126336a65ee01c5

### Derived assets

| File           | IGBP classes  |
| -------------- | ------------- |
| forests.png    | 1, 2, 3, 4, 5 |
| shrublands.png | 6, 7          |
| savannas.png   | 8, 9          |
| grasslands.png | 10            |
| wetlands.png   | 11            |
| ice.png        | 15            |
| barren.png     | 16            |

### Modifications

The original dataset was processed to produce independent
binary geographic terrain masks.

- Global grid resolution: 16384 x 8192 pixels
- Coordinate reference system: EPSG:4326
- Projection: Equirectangular
- Geographic bounds: -180, -90, 180, 90
- Resampling method: Nearest neighbor
- Output format: 1-bit PNG
- Compression: Lossless
- Original land cover classes grouped into terrain categories
- Regions outside the source coverage left unclassified

The derived assets retain the geographic coverage limitations
of the original dataset, including the absence of Antarctica.

### Derived data license

The derived terrain masks listed above are distributed under
the Creative Commons Attribution-ShareAlike 4.0 International
(CC BY-SA 4.0) license.

https://creativecommons.org/licenses/by-sa/4.0/

### Citation

Simoes, R. (2023). MODIS MCD12Q1 Land Cover and Land Use
Time Series Global Mosaics 2001-2022 (500 m)
(Version v20230818) [Dataset]. Zenodo.

https://doi.org/10.5281/zenodo.8338928

## Antarctic Terrain — Bedmap3

- Dataset: BEDMAP3 - Ice thickness, bed and surface elevation
  for Antarctica - gridding products
- Authors: Pritchard et al. (2024)
- Version: 1.0
- Publisher: NERC EDS UK Polar Data Centre
- DOI: https://doi.org/10.5285/2d0e4791-8e20-46a3-80e4-f5f6716025d2
- License: Creative Commons Attribution 4.0 International
- License URL: https://creativecommons.org/licenses/by/4.0/

### Source files

- bm3_masks.tif
- bm3_surface.tif

### Modifications

- Downsampled from 500 m to approximately 2 km.
- Classified into four Antarctic terrain categories:
  - Antarctic ice
  - Antarctic ice shelf
  - Antarctic mountain
  - Antarctic rock
- Mountain classification derived from local elevation
  variation using a 500 m relief threshold within an
  approximately 22 x 22 km neighborhood.
- Reprojected from EPSG:3031 to EPSG:4326.
- Converted to an equirectangular global raster.
- Output resolution: 16384 x 8192 pixels.
- Geographic bounds: -180, -90, 180, 90.
- Nearest-neighbor resampling.
- Exported as a lossless 8-bit categorical PNG.

The derived mountain classification is specific to
OverworldForge and is not an official Bedmap3 classification.

The derived Antarctic terrain layer is distributed under
CC BY 4.0.
