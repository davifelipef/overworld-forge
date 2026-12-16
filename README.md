[![CI](https://github.com/davifelipef/overworld-forge/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/davifelipef/overworld-forge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/davifelipef/overworld-forge)](https://github.com/davifelipef/overworld-forge/releases)
[![Python](https://img.shields.io/badge/Python-3.11%20--%203.14-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-blue)](https://github.com/davifelipef/overworld-forge/actions)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Ruff](https://img.shields.io/badge/Linter-Ruff-D7FF64?logo=ruff&logoColor=black)](https://github.com/astral-sh/ruff)
[![Live Demo](https://img.shields.io/badge/Live-Demo-2ea44f)](https://davifelipef.github.io/overworld-forge/)

# OverworldForge

**Turn real-world geography into retro game maps.**

OverworldForge is an open-source Python toolkit for transforming real-world geographic data into customizable retro-style pixel art maps.

Inspired by classic RPG overworlds, OverworldForge aims to combine geographic accuracy with the visual aesthetics of retro video games.

## Live demonstration

[**Launch the interactive editor**](https://davifelipef.github.io/overworld-forge/)

Explore the world map, create and customize locations, and move or delete them directly in your browser. No installation is required. The demonstration is automatically deployed from `main` after successful CI checks.

## Features

### Geographic processing

- Automatic Natural Earth dataset downloads, local caching, and secure ZIP extraction.
- WGS84 (EPSG:4326) coordinate normalization and equirectangular projection.
- Geographic-to-pixel and pixel-to-geographic coordinate conversion.
- Rasterization of land, oceans, lakes, and international boundaries.
- Nine bundled terrain layers at 16384 × 8192 resolution, derived from GMBA, MODIS, and Bedmap3.
- Mountain, forest, shrubland, savanna, grassland, wetland, ice, barren terrain, and independent Antarctic classification.

### Rendering and export

- Configurable map resolutions and customizable palettes through the Python API.
- Lossless PNG export without antialiasing.
- Multi-resolution XYZ tile pyramids with configurable power-of-two tile sizes.
- Automatic maximum zoom calculation and nearest-neighbor resampling.
- Versioned geographic metadata export and integration with web mapping libraries.

### Interactive editor

- Integrated local preview server with bundled Leaflet and no CDN dependency.
- Automatic map generation and tile export with content-based build caching.
- Responsive navigation, horizontal world wrapping, and overzoom.
- Twelve location sprites with nine color options and zoom-dependent scaling.
- Location creation, selection, editing, movement, and deletion.
- Animated selection and movement indicators and confirmation dialogs.
- Browser-local persistence and desktop and mobile gesture support.

### Development and distribution

- Command-line interface and offline operation after the initial dataset download.
- Automated testing on Windows and Linux with Python 3.11–3.14.
- Public editor demonstration with continuous deployment through GitHub Actions.

## Planned features

- GeoJSON import and export and project persistence.
- Undo and redo.
- Custom islands and geographic terrain editing.
- Procedural pixel art terrain rendering and customizable tilesets.
- External palettes and visual styles.
- Standalone web application export.
- Regional map generation and memory-efficient high-resolution processing.
- Self-contained geographic assets and PyPI distribution.

## Project status

OverworldForge is currently in active development.

Version 0.4.0 introduces global terrain classification and an interactive world editor, extending the geographic rasterization and tile export pipeline of previous releases.

The current renderer uses solid-color geographic terrain classes, while the editor uses pixel-art location sprites. Procedural terrain artwork is planned for a future release.

![Global terrain classification](docs/gallery/01-global-terrain-classification.png)

## Requirements

- Python 3.11 or later.
- pip.
- Internet connection for the initial Natural Earth dataset download.
- A modern web browser for the interactive editor.

Map generation, tile export, and the local editor can operate offline once the required Natural Earth datasets are available. Terrain masks, sprites, and Leaflet are bundled with the package.

## Installation

Clone the repository and install the package:

```bash
git clone https://github.com/davifelipef/overworld-forge.git
cd overworld-forge
python -m pip install -r requirements.txt
```

## Usage

The package is currently installed from the repository; PyPI distribution is planned.

### Display available commands

```bash
overworld-forge --help
```

### Display the installed version

```bash
overworld-forge version
```

### Display project information

```bash
overworld-forge info
```

### Download geographic datasets

Download the required Natural Earth datasets:

```bash
overworld-forge download
```

Downloaded datasets are cached locally and reused in subsequent operations.

To refresh previously downloaded datasets:

```bash
overworld-forge download --force
```

To specify a custom geographic data directory:

```bash
overworld-forge download --data-dir custom-data
```

### Generate a world map

```bash
overworld-forge generate
```

By default, OverworldForge generates a 4096 × 2048 PNG image at:

```text
output/world.png
```

### Generate a custom-resolution map

```bash
overworld-forge generate --width 8192 --height 4096 --output output/world-hd.png
```

World maps must maintain a 2:1 aspect ratio.

Higher resolutions require additional memory during geographic rasterization and image rendering.

### Use a custom geographic data directory

```bash
overworld-forge generate --data-dir custom-data
```

### Display generation options

```bash
overworld-forge generate --help
```

### Export a multi-resolution tile pyramid

```bash
overworld-forge export
```

By default, OverworldForge reads `output/world.png` and exports a multi-resolution tile pyramid and geographic metadata into the `output/` directory.

Map generation and tile export are independent operations. Existing world maps can be exported without downloading or rasterizing geographic datasets again.

### Export a custom source image

```bash
overworld-forge export --input output/world-hd.png
```

Source images must be PNG files with a 2:1 aspect ratio and must represent the full equirectangular world map for the exported geographic metadata to be accurate.

### Specify a custom export directory

```bash
overworld-forge export --output-dir output/web
```

### Specify a custom tile size

```bash
overworld-forge export --tile-size 512 --output-dir output/web-512
```

Tile dimensions must be positive powers of two.

### Limit the maximum zoom level

```bash
overworld-forge export --max-zoom 2 --output-dir output/web-low
```

The maximum exported zoom level cannot exceed the native zoom level supported by the source image.

### Display export options

```bash
overworld-forge export --help
```

## Geographic projection

OverworldForge currently uses an equirectangular projection with geographic coordinates normalized to WGS84 (EPSG:4326).

The global map covers the following geographic bounds:

| Coordinate        | Value |
| ----------------- | ----: |
| Minimum longitude | -180° |
| Maximum longitude |  180° |
| Minimum latitude  |  -90° |
| Maximum latitude  |   90° |

This projection provides a straightforward relationship between geographic coordinates and image coordinates, allowing external applications to accurately position geographic points of interest.

The map origin is located at the upper-left corner, corresponding to longitude -180° and latitude 90°.

Horizontal coordinates increase from west to east, while vertical coordinates increase from north to south.

### Geographic coordinate conversion

Geographic coordinates can be converted into continuous image coordinates using the following formulas:

```text
x = ((longitude + 180) / 360) × width
y = ((90 - latitude) / 180) × height
```

Image coordinates can be converted back into geographic coordinates using:

```text
longitude = (x / width) × 360 - 180
latitude  = 90 - (y / height) × 180
```

These formulas are independent of the map resolution and allow geographic markers to retain their original coordinate precision across different zoom levels.

Coordinates at the eastern and southern boundaries correspond to the outer edges of the image rather than valid pixel indices.

## Map resolutions

OverworldForge supports configurable global map resolutions while maintaining a 2:1 aspect ratio.

| Resolution    | Approximate distance per pixel at the equator |
| ------------- | --------------------------------------------: |
| 2048 × 1024   |                                      19.57 km |
| 4096 × 2048   |                                       9.78 km |
| 8192 × 4096   |                                       4.89 km |
| 16384 × 8192  |                                       2.45 km |
| 32768 × 16384 |                                       1.22 km |
| 65536 × 32768 |                                         611 m |

The actual level of geographic detail depends on the resolution and accuracy of the source datasets.

Increasing the output resolution does not necessarily introduce additional geographic detail beyond what is available in the source datasets.

Very high resolutions may require substantial memory. Memory-efficient, segmented processing is planned for future releases.

## Multi-resolution tile export

OverworldForge can export generated world maps as multi-resolution PNG tile pyramids, ready for integration with interactive web mapping libraries.

Instead of loading an entire high-resolution world map into memory on the client side, applications can request individual tiles according to the visible geographic area and current zoom level.

This approach is particularly suitable for:

- Interactive world maps.
- Retro game overworld viewers.
- Geographic points of interest.
- Static websites.
- Browser-based applications.
- Mobile map viewers.

### Export options

| Option               | Description                 | Default                  |
| -------------------- | --------------------------- | ------------------------ |
| `--input`, `-i`      | Source PNG image            | `output/world.png`       |
| `--output-dir`, `-o` | Export directory            | `output/`                |
| `--tile-size`        | Tile dimensions in pixels   | `256`                    |
| `--max-zoom`         | Maximum exported zoom level | Automatically calculated |

The export command rejects non-empty tile directories to prevent files from different tile pyramids from being mixed.

### Output structure

A default generation and export operation produces the following structure:

```text
output/
├── world.png
├── metadata.json
└── tiles/
    ├── 0/
    │   ├── 0/
    │   │   └── 0.png
    │   └── 1/
    │       └── 0.png
    ├── 1/
    ├── 2/
    └── 3/
```

Individual tiles follow the XYZ directory convention:

```text
tiles/{z}/{x}/{y}.png
```

Where:

- `z` represents the zoom level.
- `x` represents the horizontal tile coordinate.
- `y` represents the vertical tile coordinate.

Tiles use a top-left origin, with horizontal coordinates increasing eastward and vertical coordinates increasing southward.

The tile pyramid uses an equirectangular 2:1 world layout rather than the standard Web Mercator projection.

### Tile pyramid

At zoom level zero, the world map consists of two horizontal tiles and one vertical tile.

Each subsequent zoom level doubles the number of columns and rows, resulting in four times as many tiles as the previous level.

The following table illustrates the pyramid structure using the default 256 × 256 tile size.

| Zoom | Resolution    | Columns | Rows | Tiles per level | Total tiles |
| ---: | ------------- | ------: | ---: | --------------: | ----------: |
|    0 | 512 × 256     |       2 |    1 |               2 |           2 |
|    1 | 1024 × 512    |       4 |    2 |               8 |          10 |
|    2 | 2048 × 1024   |       8 |    4 |              32 |          42 |
|    3 | 4096 × 2048   |      16 |    8 |             128 |         170 |
|    4 | 8192 × 4096   |      32 |   16 |             512 |         682 |
|    5 | 16384 × 8192  |      64 |   32 |            2048 |        2730 |
|    6 | 32768 × 16384 |     128 |   64 |            8192 |       10922 |
|    7 | 65536 × 32768 |     256 |  128 |           32768 |       43690 |

A default 4096 × 2048 world map produces 170 tiles across four zoom levels.

### Automatic zoom calculation

OverworldForge automatically calculates the highest supported zoom level based on the source image dimensions and the selected tile size.

For source images whose dimensions do not exactly match a supported pyramid resolution, the highest exported zoom level uses the largest supported resolution that does not exceed the source dimensions.

Source images are never artificially enlarged during tile generation.

### Resampling

All zoom levels are generated directly from the original source image using nearest-neighbor resampling.

This approach prevents the introduction of interpolated colors and preserves the original color palette.

Generating each level independently also avoids cumulative resampling artifacts.

### Storage efficiency

PNG compression is particularly effective for maps containing large areas of uniform colors.

Before terrain classification was introduced, the default 4096 × 2048 world map produced the following benchmark results:

| Property       |    Result |
| -------------- | --------: |
| Tile size      | 256 × 256 |
| Zoom levels    |         4 |
| Total tiles    |       170 |
| Total PNG size | ~0.35 MiB |

These historical results illustrate PNG compression efficiency; they are not a measurement of the current terrain-classified map.

Actual storage requirements depend on map resolution, geographic complexity, color palettes, textures, and visual styles.

Future procedural pixel art rendering may significantly increase individual tile sizes.

## Geographic metadata

Each exported tile pyramid includes a versioned `metadata.json` file describing its geographic and structural properties.

This metadata allows external applications to dynamically configure map viewers without hardcoding map dimensions, geographic bounds, tile sizes, or zoom levels.

### Metadata schema

| Property            | Description                                    |
| ------------------- | ---------------------------------------------- |
| `schema_version`    | Metadata schema version                        |
| `generator`         | Generator name and installed version           |
| `projection`        | Geographic projection                          |
| `crs`               | Coordinate reference system                    |
| `bounds`            | Geographic boundaries                          |
| `source_dimensions` | Original source image dimensions               |
| `tile_size`         | Individual tile dimensions                     |
| `min_zoom`          | Minimum available zoom level                   |
| `max_zoom`          | Maximum exported zoom level                    |
| `tile_scheme`       | Tile coordinate convention                     |
| `tile_url_template` | Relative tile URL template                     |
| `total_tiles`       | Total number of exported tiles                 |
| `levels`            | Dimensions and tile information for each level |

### Example metadata

```json
{
  "schema_version": "1.0",
  "generator": {
    "name": "OverworldForge",
    "version": "0.4.0"
  },
  "projection": "equirectangular",
  "crs": "EPSG:4326",
  "bounds": {
    "west": -180.0,
    "south": -90.0,
    "east": 180.0,
    "north": 90.0
  },
  "source_dimensions": {
    "width": 4096,
    "height": 2048
  },
  "tile_size": 256,
  "min_zoom": 0,
  "max_zoom": 3,
  "tile_scheme": "xyz",
  "tile_url_template": "tiles/{z}/{x}/{y}.png",
  "total_tiles": 170,
  "levels": [
    {
      "zoom": 0,
      "width": 512,
      "height": 256,
      "columns": 2,
      "rows": 1,
      "tile_count": 2
    },
    {
      "zoom": 1,
      "width": 1024,
      "height": 512,
      "columns": 4,
      "rows": 2,
      "tile_count": 8
    },
    {
      "zoom": 2,
      "width": 2048,
      "height": 1024,
      "columns": 8,
      "rows": 4,
      "tile_count": 32
    },
    {
      "zoom": 3,
      "width": 4096,
      "height": 2048,
      "columns": 16,
      "rows": 8,
      "tile_count": 128
    }
  ]
}
```

The metadata schema is versioned independently of the OverworldForge package.

The current metadata format is an OverworldForge-specific schema and does not implement the TileJSON specification.

## Pixel-perfect rendering

OverworldForge renders classified geographic data directly into solid-color pixels without antialiasing or color interpolation.

Generated PNG images and tiles use lossless compression.

To preserve the intended pixel art appearance when displaying or enlarging generated maps, external applications should use nearest-neighbor interpolation.

For web applications, this can be achieved using CSS:

```css
image-rendering: pixelated;
```

For Leaflet applications:

```css
.leaflet-tile,
.leaflet-image-layer {
  image-rendering: crisp-edges;
  image-rendering: pixelated;
}
```

### Native zoom and overzoom

The native maximum zoom level represents the highest resolution available in an exported tile pyramid.

External mapping applications can support additional visual zoom levels by enlarging existing tiles without requesting higher-resolution geographic data.

This technique is known as overzoom.

For example, a map with a native maximum zoom level of 3 can be displayed at higher zoom levels:

| Display zoom | Magnification | Original pixel size |
| -----------: | ------------: | ------------------: |
|            3 |            1× |               1 × 1 |
|            4 |            2× |               2 × 2 |
|            5 |            4× |               4 × 4 |
|            6 |            8× |               8 × 8 |
|            7 |           16× |             16 × 16 |

Overzoom does not introduce additional geographic detail, but it allows users to enlarge the existing map while preserving its pixel art appearance.

## Default color palette

The default palette includes basic geographic features and classified terrain categories.

| Feature              | RGB           | Hex       |
| -------------------- | ------------- | --------- |
| Ocean                | 37, 75, 128   | `#254B80` |
| Land                 | 142, 175, 105 | `#8EAF69` |
| Lake                 | 84, 143, 189  | `#548FBD` |
| International border | 75, 94, 60    | `#4B5E3C` |
| Mountain             | 140, 120, 101 | `#8C7865` |
| Forest               | 56, 119, 71   | `#387747` |
| Shrubland            | 135, 145, 93  | `#87915D` |
| Savanna              | 184, 172, 96  | `#B8AC60` |
| Grassland            | 181, 201, 137 | `#B5C989` |
| Wetland              | 84, 142, 135  | `#548E87` |
| Ice                  | 225, 234, 240 | `#E1EAF0` |
| Barren               | 216, 180, 120 | `#D8B478` |
| Antarctic ice        | 237, 244, 248 | `#EDF4F8` |
| Antarctic ice shelf  | 180, 213, 231 | `#B4D5E7` |
| Antarctic mountain   | 140, 175, 197 | `#8CAFC5` |
| Antarctic rock       | 154, 136, 118 | `#9A8876` |

Custom color palettes are currently supported through the Python rendering API.

External palette configuration and additional visual styles are planned for future releases.

## Interactive World Editor

Launch the integrated editor:

```bash
overworld-forge preview
```

The preview automatically generates the world map and exports its tiles when necessary. Download the required Natural Earth datasets first if they are not already available:

```bash
overworld-forge download
```

The local server opens the editor in your browser, normally at `http://127.0.0.1:8000/`. Stop the server with Ctrl+C.

### Preview options

```bash
overworld-forge preview --help
overworld-forge preview --port 8080
overworld-forge preview --force
```

The preview uses content-based caching to reuse generated maps and tiles when their inputs have not changed. The `--force` option requests a rebuild.

### Editor controls

| Action                 | Desktop                            | Mobile                       |
| ---------------------- | ---------------------------------- | ---------------------------- |
| Navigate               | Click and drag                     | Touch and drag               |
| Zoom                   | Mouse wheel or double-click on map | Pinch or double-tap on map   |
| Create location        | Right-click on map                 | Long press on map            |
| Select / view location | Click sprite                       | Tap sprite                   |
| Edit location          | Right-click sprite                 | Long press on sprite         |
| Move location          | Double-click sprite, then drag     | Double-tap sprite, then drag |
| Delete location        | Delete key or editor               | Editor                       |
| Cancel movement        | Escape or confirmation dialog      | Confirmation dialog          |

Location movement requires confirmation before the new coordinates are saved. Locations can be customized with twelve sprite types and nine color options, including the original palette.

Location records are currently stored in browser `localStorage`. They persist across reloads in the same browser and origin, but are not synchronized between devices. Clearing browser storage can remove them. GeoJSON import and export are planned.

### Leaflet integration

The editor uses bundled [Leaflet](https://leafletjs.com/) 1.9.4, a custom equirectangular coordinate reference system, dynamic metadata loading, on-demand tiles, horizontal world wrapping, and pixel-preserving overzoom. No JavaScript build system or external CDN is required.

Exported tile pyramids and geographic metadata are static files and can be consumed by independent web applications without Python or a dedicated tile server at runtime. A standalone final-map web export command is planned; the current `export` command exports tiles and metadata only.

## Project structure

```text
overworld-forge/
├── .github/workflows/
├── docs/gallery/
├── src/overworld_forge/
│   ├── assets/
│   │   ├── ATTRIBUTIONS.md
│   │   ├── terrain/
│   │   └── viewer/
│   │       ├── index.html
│   │       ├── THIRD_PARTY_LICENSES.md
│   │       ├── css/
│   │       ├── js/
│   │       ├── sprites/locations/
│   │       └── vendor/leaflet/
│   ├── export/
│   ├── geography/
│   ├── rendering/
│   ├── build.py
│   ├── cache.py
│   ├── cli.py
│   ├── config.py
│   ├── preview.py
│   └── preview_build.py
├── tests/
├── tools/
│   ├── terrain/
│   └── preview/build.py
├── CHANGELOG.md
├── LICENSE
├── README.md
├── pyproject.toml
├── requirements.txt
└── requirements-dev.txt
```

This is a simplified directory tree. Downloaded source datasets and generated maps are excluded from version control. Derived terrain assets and viewer resources are bundled with the package. Development tools are kept separately from the runtime package.

## Current limitations

- Only global equirectangular maps are currently supported.
- Geographic rasterization, rendering, and tile export process complete images in memory.
- Very high resolutions may encounter memory constraints or Pillow image-size safety limits.
- Source resolutions that do not match supported tile pyramid dimensions are downsampled; small features may disappear at lower zoom levels.
- Manual tile export rejects non-empty tile directories; interrupted exports may leave incomplete files.
- Metadata uses an OverworldForge-specific schema rather than TileJSON.
- Terrain masks have a fixed native resolution; enlarging them does not add geographic detail.
- Land cover classification is based on 2021 MODIS data and retains its source coverage limitations. Barren terrain is not a dedicated desert classification.
- Antarctic mountain classification is an OverworldForge-specific approximation based on local relief.
- The renderer uses solid-color terrain classes; procedural terrain tilesets are not yet implemented.
- Natural Earth source datasets are still required for base map generation.
- Locations are stored locally in the browser; portable project files, undo/redo, and standalone web export are not yet implemented.

## Development

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run tests:

```bash
pytest -v
```

Run tests with coverage:

```bash
pytest -v --cov=overworld_forge --cov-report=term-missing
```

Check code quality:

```bash
ruff check .
ruff format --check .
```

Automatically fix supported linting issues and format the code:

```bash
ruff check . --fix
ruff format .
```

### Automated testing

The automated test suite covers the CLI, dataset downloading and caching, secure extraction, geographic loading and coordinate conversion, rasterization, rendering, palette validation, PNG export, tile pyramids, metadata, and invalid input handling.

The interactive editor has also been manually validated on desktop and a physical mobile device. Automated Python coverage does not measure JavaScript editor behavior.

### Validation results

Version 0.4.0 was validated with the following results:

- 77 automated tests passed.
- 61% overall Python line coverage.
- 100% line coverage for tile and metadata export modules.
- All Ruff linting and formatting checks passed.
- Continuous integration across eight Windows and Linux environments.
- Manual desktop and mobile validation of the interactive world editor.
- Successful automated deployment to GitHub Pages.

Automated test coverage for the newly introduced terrain classification, caching, and preview modules will be expanded in future development iterations.

## Continuous integration

GitHub Actions runs Ruff linting, formatting checks, and Pytest with coverage on Windows and Linux across Python 3.11, 3.12, 3.13, and 3.14.

After successful checks on `main`, the CI workflow generates the world map, exports its tiles, builds the static editor demonstration, and deploys it directly to GitHub Pages. Pull requests do not deploy the demonstration.

The internal `tools/preview/build.py` script packages existing map tiles, metadata, viewer assets, and licensing files into `output/demo/`. It is a development tool, not a public CLI export command.

## Roadmap

| Version | Milestone                                           | Status    |
| ------- | --------------------------------------------------- | --------- |
| v0.1.0  | Project foundation and CLI                          | Completed |
| v0.2.0  | Geographic rasterization and PNG export             | Completed |
| v0.3.0  | Multi-resolution tiles and geographic metadata      | Completed |
| v0.4.0  | Terrain classification and interactive world editor | Completed |
| v0.5.0  | Project persistence and GeoJSON                     | Planned   |
| v0.6.0  | Custom geography and terrain editing                | Planned   |
| v0.7.0  | Retro pixel art rendering                           | Planned   |
| v0.8.0  | Standalone web export                               | Planned   |
| v0.9.0  | Packaging and distribution                          | Planned   |
| v1.0.0  | First stable release                                | Planned   |

Future version assignments are provisional.

## Geographic data sources

| Source                                                                  | Purpose                                       | License       |
| ----------------------------------------------------------------------- | --------------------------------------------- | ------------- |
| [Natural Earth](https://www.naturalearthdata.com/)                      | Land, lakes, international boundaries (1:10m) | Public domain |
| [GMBA Mountain Inventory v2.0](https://www.earthenv.org/mountains)      | Mountain terrain                              | CC BY 4.0     |
| [MODIS MCD12Q1 global mosaics](https://doi.org/10.5281/zenodo.8338928)  | Land cover (2021)                             | CC BY-SA 4.0  |
| [Bedmap3](https://doi.org/10.5285/2d0e4791-8e20-46a3-80e4-f5f6716025d2) | Antarctic terrain                             | CC BY 4.0     |

Natural Earth datasets: `ne_10m_land`, `ne_10m_lakes`, and `ne_10m_admin_0_boundary_lines_land`.

The GMBA, MODIS, and Bedmap3 sources are processed into bundled terrain layers. Their original source files are not required at runtime. See [ATTRIBUTIONS.md](src/overworld_forge/assets/ATTRIBUTIONS.md) for citations, processing details, and licenses.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for release history, new features, improvements, and bug fixes.

## License

The OverworldForge software is licensed under the [MIT License](LICENSE).

Geographic data and derived assets retain their respective licenses:

- Natural Earth: public domain.
- GMBA-derived mountain layer: CC BY 4.0.
- MODIS-derived land cover layers: CC BY-SA 4.0.
- Bedmap3-derived Antarctic terrain layer: CC BY 4.0.
- Generated map imagery and tiles incorporating MODIS-derived layers, including the official demonstration map: CC BY-SA 4.0.

See [ATTRIBUTIONS.md](src/overworld_forge/assets/ATTRIBUTIONS.md) for source information, modifications, citations, and applicable licenses.

Bundled Leaflet is licensed under BSD 2-Clause. See [THIRD_PARTY_LICENSES.md](src/overworld_forge/assets/viewer/THIRD_PARTY_LICENSES.md).

The MIT software license does not supersede the licenses of geographic data or third-party resources.
