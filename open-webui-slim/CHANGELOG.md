# Changelog

All notable changes to the **Open WebUI (Slim)** Home Assistant OS add-on are documented in this file.

## [0.14.3.4] - 2026-12-26

### Fixed
- Switched packaging version suffix from `-<rev>` to `.<rev>` (`0.14.3-4` → `0.14.3.4`) so Home Assistant's `AwesomeVersion` unlocks the Update button (`0.14.3.4 > 0.14.3`, whereas `0.14.3-4` sorted as a SemVer pre-release). Base image remains synced with upstream `ghcr.io/open-webui/open-webui:v0.14.3-slim`.

## [0.14.3-4] - 2026-12-21

### Changed
- Added explicit rule in `default_system_prompt.md` to follow `mcp_ha_search` with `mcp_ha_get_history(..., start_time="24h", summary=true)` on history questions.

## [0.14.3-3] - 2026-12-21

### Changed
- Refined bundled `default_system_prompt.md`: omit `query` for `domain_filter="lock"` and pass `summary=true` to `mcp_ha_get_history` to avoid misreading window-start snapshots as unlock events.

## [0.14.3-2] - 2026-12-21

### Changed
- Updated bundled `default_system_prompt.md`: single area ID per `mcp_ha_search` call, `input_boolean` + `query="front_door"` for Front Door open/closed, and `domain_filter="lock"` for SwitchBot Lock Ultra status/control.

## [0.14.3-1] - 2026-12-20

### Added
- Bundled positive-only default Home Assistant voice assistant prompt (`default_system_prompt.md`) with `state_filter="on"` and per-room `mcp_ha_search` examples.
- Non-destructive startup seeder (`apply_default_prompt.py`) controlled by `apply_default_system_prompt` (default `true`) and `overwrite_system_prompt` (default `false`). Supports custom override at `/app/backend/data/default_system_prompt.md`.

### Changed
- Packaging bump to `0.14.3-1`; upstream base image remains `ghcr.io/open-webui/open-webui:v0.14.3-slim`.

## [0.14.3] - 2026-12-19

### Added
- Initial release tracking official upstream [`ghcr.io/open-webui/open-webui:v0.14.3-slim`](https://github.com/open-webui/open-webui/releases/tag/v0.14.3) for `amd64` and `aarch64`.
- Python-based `run.sh` option loader (no `jq` dependency) with NUL-delimited `export` handling (no `eval`) and automatic log redaction for sensitive keys (`KEY`, `TOKEN`, `SECRET`, `PASS`, `AUTH`).
- Persistent `/app/backend/data` mapping via `addon_config` for automatic inclusion in Home Assistant backups.
- `DOCS.md`, `icon.png`, and `logo.png` assets for the Home Assistant Add-on Store UI.

### Fixed
- Overrode Docker's inherited upstream `HEALTHCHECK` with `healthcheck.py` (Python 3 stdlib, no `jq`) reading `/data/options.json` directly so custom ports report `healthy` (`--start-period=60s`, fixes [`lindehoff/addon-open-webui#176`](https://github.com/lindehoff/addon-open-webui/issues/176)).
- Unified `PORT`, `WEBUI_PORT`, and `OPEN_WEBUI_PORT` fallback precedence in `run.sh` to use the effective configured port (matching `healthcheck.py`).
