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

## Features

- Real-world geographic data processing.
- Automatic geographic dataset downloads.
- Local geographic dataset caching.
- Secure ZIP archive extraction.
- Geographic coordinate normalization using WGS84.
- Equirectangular world map projection.
- Geographic-to-pixel and pixel-to-geographic coordinate conversion.
- Rasterization of land, oceans, lakes, and international borders.
- Customizable color palettes through the Python rendering API.
- Configurable map resolutions.
- Lossless PNG image export.
- Pixel-perfect rendering without antialiasing.
- Multi-resolution map tile generation.
- Configurable power-of-two tile dimensions.
- Automatic maximum zoom level calculation.
- XYZ PNG tile export.
- Nearest-neighbor resampling for palette preservation.
- Versioned geographic metadata export.
- Integration with web mapping libraries.
- Leaflet map viewer example.
- Geographic marker positioning and overzoom support.
- Offline map generation and tile export after downloading the required datasets.
- Command-line interface.
- Automated testing on Windows and Linux.

## Planned features

- Regional map generation.
- Elevation and terrain classification.
- Forests, mountains, deserts, and plains.
- Biome and vegetation classification.
- Procedural pixel art rendering.
- Customizable pixel art tilesets.
- Customizable styles and external color palettes.
- Memory-efficient processing of high-resolution maps.

## Project status

OverworldForge is currently in active development.

Version 0.3.0 introduces multi-resolution map tile generation and geographic metadata export, extending the geographic processing and rendering pipeline introduced in version 0.2.0.

The current implementation supports geographic dataset downloading, coordinate normalization, rasterization, customizable color palettes, PNG image export, multi-resolution tile generation, and geographic metadata export.

Generated maps can now be integrated into interactive web applications using mapping libraries such as Leaflet.

Upcoming releases will introduce elevation data, terrain classification, biome classification, vegetation, and procedural pixel art rendering.

## Requirements

- Python 3.11 or later.
- pip.
- Internet connection for the initial geographic dataset download.

Map generation and tile export can be performed entirely offline once the required datasets have been downloaded.

The included Leaflet example requires an internet connection to load the Leaflet library from a CDN.

## Installation

Clone the repository and install the package:

```bash
git clone https://github.com/davifelipef/overworld-forge.git
cd overworld-forge
python -m pip install -r requirements.txt
```

## Usage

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

During development, the default 4096 × 2048 world map produced the following results:

| Property       |    Result |
| -------------- | --------: |
| Tile size      | 256 × 256 |
| Zoom levels    |         4 |
| Total tiles    |       170 |
| Total PNG size | ~0.35 MiB |

These results demonstrate the storage efficiency of the current geographic rendering pipeline.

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
    "version": "0.3.0"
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

The current implementation includes a default color palette for basic geographic features.

| Feature              | RGB           | Hex       |
| -------------------- | ------------- | --------- |
| Ocean                | 37, 75, 128   | `#254B80` |
| Land                 | 142, 175, 105 | `#8EAF69` |
| Lake                 | 84, 143, 189  | `#548FBD` |
| International border | 75, 94, 60    | `#4B5E3C` |

Custom color palettes are currently supported through the Python rendering API.

External palette configuration and additional visual styles are planned for future releases.

## Leaflet integration

A working integration example using [Leaflet](https://leafletjs.com/) is available in the `examples/leaflet/` directory.

The example uses HTML, CSS, and JavaScript without requiring a JavaScript build system.

### Generate the example map

Download the required geographic datasets:

```bash
overworld-forge download
```

Generate a world map:

```bash
overworld-forge generate
```

Export the tile pyramid:

```bash
overworld-forge export --output-dir output/web
```

### Run the example

From the repository root, start a local HTTP server:

```bash
python -m http.server 8000 --bind 127.0.0.1
```

Open the following address in a web browser:

```text
http://127.0.0.1:8000/examples/leaflet/
```

The example must be served through HTTP rather than opened directly using the `file://` protocol.

An internet connection is required to load Leaflet 1.9.4 from the CDN.

### Example features

- Dynamic geographic metadata loading.
- Custom equirectangular coordinate reference system.
- On-demand tile loading.
- Geographic marker positioning.
- Mouse wheel zoom.
- Mouse drag navigation.
- Touch navigation support.
- Geographic map boundaries.
- Pixel-perfect map rendering.
- Zooming beyond native map resolution.
- Real-time zoom and geographic coordinate display.

### Geographic markers

The example includes six geographic points of interest:

- São Paulo, Brazil.
- Tokyo, Japan.
- London, United Kingdom.
- New York, United States.
- Cairo, Egypt.
- Sydney, Australia.

These markers demonstrate how geographic coordinates can be used directly with the custom equirectangular coordinate reference system.

Marker positions remain geographically consistent across different zoom levels.

### Static website integration

Exported tile pyramids and geographic metadata consist entirely of static files.

Applications consuming these files do not require Python, a geographic processing service, a database, or a dedicated map tile server at runtime.

Generated maps can therefore be hosted using static website hosting platforms such as GitHub Pages.

## Project structure

```text
overworld-forge/
├── .github/
│   └── workflows/
├── examples/
│   └── leaflet/
│       ├── index.html
│       ├── style.css
│       └── map.js
├── src/
│   └── overworld_forge/
│       ├── export/
│       │   ├── __init__.py
│       │   ├── metadata.py
│       │   └── tiles.py
│       ├── geography/
│       │   ├── __init__.py
│       │   ├── downloader.py
│       │   ├── loader.py
│       │   └── rasterizer.py
│       ├── rendering/
│       │   ├── __init__.py
│       │   ├── palette.py
│       │   └── renderer.py
│       ├── __init__.py
│       ├── cli.py
│       └── config.py
├── tests/
│   ├── test_cli.py
│   ├── test_downloader.py
│   ├── test_loader.py
│   ├── test_metadata.py
│   ├── test_rasterizer.py
│   ├── test_renderer.py
│   └── test_tiles.py
├── CHANGELOG.md
├── LICENSE
├── README.md
├── pyproject.toml
├── requirements.txt
└── requirements-dev.txt
```

Downloaded geographic datasets and generated map files are stored locally and are excluded from version control.

## Current limitations

- Only global equirectangular maps are currently supported.
- Geographic rasterization and image rendering require the full map to be processed in memory.
- Very high-resolution source images may encounter Pillow image-size safety limits.
- Tile export currently processes complete zoom-level images in memory.
- Source resolutions that do not match supported tile pyramid dimensions are downsampled.
- Small geographic features may disappear at lower zoom levels due to nearest-neighbor resampling.
- Interrupted export operations may leave incomplete tile directories.
- Existing non-empty tile directories must be removed or replaced with a different export destination before exporting again.
- Geographic metadata uses an OverworldForge-specific schema.
- The current renderer uses a basic geographic color palette.
- Elevation, vegetation, biomes, and procedural pixel art tilesets are not yet implemented.

These limitations will be addressed progressively throughout future releases.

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

The version 0.3.0 development test suite includes 77 automated tests covering:

- Command-line interface.
- Geographic dataset downloading.
- Dataset caching.
- Secure archive extraction.
- Geographic dataset loading.
- Coordinate reference system normalization.
- Geographic coordinate conversion.
- Geographic rasterization.
- Image rendering.
- Color palette validation.
- PNG image export.
- Tile pyramid configuration.
- Automatic zoom calculation.
- Nearest-neighbor resampling.
- Tile generation and export.
- Geographic metadata generation.
- JSON metadata export.
- Invalid input handling.

The local development validation achieved 91% overall line coverage, including 100% line coverage for the tile and metadata export modules.

## Continuous integration

OverworldForge uses GitHub Actions to automatically validate code quality and run automated tests.

The continuous integration workflow covers the following environments:

- Windows.
- Linux.
- Python 3.11.
- Python 3.12.
- Python 3.13.
- Python 3.14.

## Roadmap

| Version | Milestone                                          | Status    |
| ------- | -------------------------------------------------- | --------- |
| v0.1.0  | Project foundation and command-line interface      | Completed |
| v0.2.0  | Geographic rasterization and PNG export            | Completed |
| v0.3.0  | Multi-resolution map tiles and geographic metadata | Completed |
| v0.4.0  | Elevation and terrain classification               | Planned   |
| v0.5.0  | Biome and vegetation classification                | Planned   |
| v0.6.0  | Procedural pixel art tilesets                      | Planned   |
| v0.7.0  | Custom styles and color palettes                   | Planned   |
| v1.0.0  | Complete overworld map generator                   | Planned   |

## Geographic data sources

### Current sources

OverworldForge currently uses geographic datasets from [Natural Earth](https://www.naturalearthdata.com/) at the 1:10m scale.

The following datasets are used:

- `ne_10m_land`
- `ne_10m_lakes`
- `ne_10m_admin_0_boundary_lines_land`

Natural Earth geographic data is in the public domain.

### Planned sources

- [ESA WorldCover](https://esa-worldcover.org/) — land cover and vegetation classification.
- [NOAA ETOPO](https://www.ncei.noaa.gov/products/etopo-global-relief-model) — global elevation and relief data.

Additional geographic data sources may be introduced as the project evolves.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for release history, new features, improvements, and bug fixes.

## License

The OverworldForge software is licensed under the MIT License.

Bundled geographic datasets and derived terrain layers are
distributed under their respective licenses:

- GMBA-derived mountain layer: CC BY 4.0.
- MODIS-derived land cover layers: CC BY-SA 4.0.

See [ATTRIBUTIONS.md](src/overworld_forge/assets/ATTRIBUTIONS.md)
for detailed source information, modifications, citations,
and applicable licenses.
