# Changelog

All notable changes to the **Open WebUI (Slim)** Home Assistant OS add-on are documented in this file.

## [0.14.3] - 2026-12-19

### Added
- Initial release tracking official upstream [`ghcr.io/open-webui/open-webui:v0.14.3-slim`](https://github.com/open-webui/open-webui/releases/tag/v0.14.3) for `amd64` and `aarch64`.
- Python-based `run.sh` option loader (no `jq` dependency) with NUL-delimited `export` handling (no `eval`) and automatic log redaction for sensitive keys (`KEY`, `TOKEN`, `SECRET`, `PASS`, `AUTH`).
- Persistent `/app/backend/data` mapping via `addon_config` for automatic inclusion in Home Assistant backups.
- `DOCS.md`, `icon.png`, and `logo.png` assets for the Home Assistant Add-on Store UI.
