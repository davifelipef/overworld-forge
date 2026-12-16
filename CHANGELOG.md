# Changelog

All notable changes to OverworldForge will be documented in this file.

## [0.4.0] - 2026-12-16

### Added

#### Geographic Terrain

- Global mountain terrain layer derived from GMBA Mountain Inventory v2.0.
- Global land cover classification derived from MODIS MCD12Q1.
- Independent Antarctic terrain classification derived from Bedmap3.
- Nine bundled geographic terrain layers at 16384 × 8192 resolution.
- Dedicated terrain classification and resource-loading modules.
- Geographic data attribution and derivative asset licensing documentation.

#### Interactive World Editor

- Integrated browser-based map preview server.
- Bundled Leaflet library for offline map visualization.
- Automatic map generation and tile export when launching the preview.
- Content-based build caching.
- Responsive map navigation with horizontal world wrapping.
- Twelve original pixel-art location sprites.
- Nine sprite color options, including the original palette.
- Dynamic sprite scaling based on map zoom.
- Interactive location creation, selection, editing, movement, and deletion.
- Animated location selection and movement indicators.
- Coordinate-based movement confirmation.
- Reusable confirmation dialog component.
- Persistent location storage using browser localStorage.
- Desktop and mobile gesture support.

#### Infrastructure

- Static editor demonstration build script.
- Public interactive demonstration hosted on GitHub Pages.
- Automated demonstration deployment through GitHub Actions.
- Deployment gated by successful continuous integration checks.
- Geographic terrain classification showcase.

### Changed

- Extended the terrain classification system and rendering palette.
- Reorganized bundled viewer assets into dedicated JavaScript, CSS, sprite, and vendor directories.
- Separated map generation and tile export logic from CLI commands.
- Improved map rendering during zoom and navigation.
- Replaced the dedicated editor toggle with contextual map interactions.
- Updated geographic data attribution and licensing documentation.
- Added project status and live demonstration badges.

### Fixed

- Map tile gaps during navigation and zoom transitions.
- Incorrect location selection state after movement cancellation.
- Mobile popup sizing and editor layout.
- Minimum zoom enforcement during mobile pinch gestures.
- Static asset paths when hosted in web subdirectories.
- Unnecessary favicon requests.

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
