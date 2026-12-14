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
- Offline map generation after downloading the required datasets.
- Command-line interface.
- Automated testing on Windows and Linux.

## Planned features

- Regional map generation.
- Elevation and terrain classification.
- Forests, mountains, deserts, and plains.
- Procedural pixel art rendering.
- Customizable pixel art tilesets.
- Customizable styles and external color palettes.
- Multi-resolution map tile export.
- Geographic metadata export.
- Memory-efficient processing of high-resolution maps.

## Project status

OverworldForge is currently in active development.

Version 0.2.0 introduces a functional geographic processing and rendering pipeline capable of generating global maps from real-world geographic datasets.

The current implementation supports geographic dataset downloading, coordinate normalization, rasterization, customizable color palettes, and PNG image export.

Upcoming releases will introduce multi-resolution map tiles, elevation data, biome classification, and procedural pixel art rendering.

## Requirements

- Python 3.11 or later.
- pip.
- Internet connection for the initial geographic dataset download.

Map generation can be performed entirely offline once the required datasets have been downloaded.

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

## Map resolutions

OverworldForge supports configurable global map resolutions while maintaining a 2:1 aspect ratio.

| Resolution    | Approximate distance per pixel at the equator |
| ------------- | --------------------------------------------: |
| 2048 × 1024   |                                      19.57 km |
| 4096 × 2048   |                                       9.78 km |
| 8192 × 4096   |                                       4.89 km |
| 16384 × 8192  |                                       2.45 km |
| 32768 × 16384 |                                       1.22 km |

The actual level of geographic detail depends on the resolution and accuracy of the source datasets.

Very high resolutions may require substantial memory. Memory-efficient, segmented processing is planned for future releases.

## Pixel-perfect rendering

OverworldForge renders classified geographic data directly into solid-color pixels without antialiasing or color interpolation.

Generated PNG images use lossless compression.

To preserve the intended pixel art appearance when displaying or enlarging generated maps, external applications should use nearest-neighbor interpolation.

For web applications, this can be achieved using CSS:

```css
image-rendering: pixelated;
```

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
| v0.3.0  | Multi-resolution map tiles and geographic metadata | Planned   |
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

## License

OverworldForge is released under the MIT License.

External geographic datasets may be subject to their own licensing terms.
