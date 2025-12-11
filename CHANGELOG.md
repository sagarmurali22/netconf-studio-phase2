# Changelog

## [Unreleased]

### Added
- Web interface scaffold (`web/` directory) using FastAPI.
- CI workflow for web app smoke tests and unit tests.

### Removed
- Windows Installer build artifacts (`NETCONF Studio.spec`, `build/`, `dist/`).
- Removed .exe generation steps.

### Changed
- Moved installer artifacts to `backup/installer-preserve/`.
- Updated project structure to support web-first distribution.
