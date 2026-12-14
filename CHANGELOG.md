# Changelog

All notable changes to OverworldForge will be documented in this file.

## [0.3.0] - 2026-12-14

### Added

- Multi-resolution map tile pyramid generation.
- Configurable power-of-two tile dimensions.
- Automatic maximum zoom level calculation.
- XYZ PNG tile export.
- Nearest-neighbor resampling for palette preservation.
- Versioned geographic metadata schema.
- JSON metadata export.
- New `export` CLI command.
- Configurable input path, output directory, tile size and maximum zoom.
- Protection against exporting into non-empty tile directories.
- Leaflet integration example with a custom equirectangular CRS.
- Geographic marker positioning and overzoom support.
- 39 new automated tests covering tile generation, metadata and CLI integration.

### Changed

- Expanded the project architecture with a dedicated export package.
- Increased automated test coverage to 91%.

### Fixed

- CLI option declarations using Typer's Annotated syntax.
- Pillow deprecation warning in palette preservation tests.

## [0.2.0] - 2026-12-14

### Added

- Automatic Natural Earth dataset downloader.
- Local geographic dataset caching.
- Secure ZIP archive extraction.
- Geographic dataset loading and WGS84 normalization.
- Equirectangular world map rasterization.
- Geographic and pixel coordinate conversion.
- Land, ocean, lake, and international border classification.
- Default RGB color palette.
- Custom palette support through the rendering API.
- Configurable map resolution.
- PNG rendering and export.
- `download` and `generate` CLI commands.
- Automated tests for geographic processing and image rendering.

### Fixed

- Affine matrix multiplication deprecation warning.
- ANSI escape sequence handling in CLI tests across different environments.

## [0.1.0]

### Added

- Initial project structure.
- Python package configuration.
- Typer-based command-line interface.
- Version and information commands.
- Automated testing and continuous integration.
- MIT license.
