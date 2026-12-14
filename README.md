# OverworldForge

**Turn real-world geography into retro game maps.**

OverworldForge is an open-source Python toolkit for transforming real-world geographic data into customizable retro-style pixel art maps.

Inspired by classic RPG overworlds, OverworldForge aims to combine geographic accuracy with the visual aesthetics of retro video games.

## Planned features

- Real-world geographic data processing.
- Global and regional map generation.
- International borders.
- Terrain classification.
- Forests, mountains, deserts, plains, and oceans.
- Customizable pixel art tilesets.
- Customizable color palettes.
- Multiple map resolutions.
- PNG image export.
- Multi-resolution map tile export.
- Geographic metadata export.
- Offline map generation.
- Command-line interface.

## Project status

OverworldForge is currently in early development.

The command-line interface and development infrastructure are available. Geographic processing, rendering, and export capabilities are planned for upcoming releases.

## Requirements

- Python 3.11 or later.
- pip.

## Installation

Clone the repository and install the package:

```bash
git clone https://github.com/davifelipef/overworld-forge.git
cd overworld-forge
python -m pip install -r requirements.txt
```

## Usage

Display available commands:

```bash
overworld-forge --help
```

Display the installed version:

```bash
overworld-forge version
```

Display project information:

```bash
overworld-forge info
```

## Development

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run tests:

```bash
pytest -v
```

Check code quality:

```bash
ruff check .
ruff format --check .
```

## Planned geographic data sources

- [Natural Earth](https://www.naturalearthdata.com/)
- [ESA WorldCover](https://esa-worldcover.org/)
- [NOAA ETOPO](https://www.ncei.noaa.gov/products/etopo-global-relief-model)

## License

OverworldForge is released under the MIT License. External geographic datasets may be subject to their own licensing terms.
