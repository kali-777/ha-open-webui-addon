# Changelog

All notable changes to this repository are documented in this file.

## [0.14.3.4] - 2026-12-26

### Fixed
- Switched add-on packaging version suffix from `-<rev>` to `.<rev>` (`0.14.3-4` → `0.14.3.4`) so Home Assistant's `AwesomeVersion` treats it as newer than `0.14.3` instead of a SemVer pre-release (fixes greyed-out Update button while keeping base version synced with upstream `v0.14.3-slim`).
- Updated CI version-parity check (`.github/workflows/ci.yml`) and daily upstream bumper (`.github/workflows/bump-open-webui.yml`) to extract the 3-part base semver from both `X.Y.Z.rev` and legacy `X.Y.Z-rev` versions.

## [0.14.3-4] - 2026-12-21

### Changed
- Added explicit positive rule in `open-webui-slim/default_system_prompt.md` instructing models to follow `mcp_ha_search` with `mcp_ha_get_history(entity_ids=["<exact_id>"], start_time="24h", summary=true)` for history (`when was ... last ...`) questions.

## [0.14.3-3] - 2026-12-21

### Changed
- Refined `open-webui-slim/default_system_prompt.md`: omit `query` when calling `mcp_ha_search(domain_filter="lock")` and pass `summary=true` to `mcp_ha_get_history` so `changes=0` / window-start snapshots are reported accurately as unchanged.

## [0.14.3-2] - 2026-12-21

### Changed
- Updated `open-webui-slim/default_system_prompt.md` to use single exact area IDs per `mcp_ha_search` call (avoiding `ha-mcp-server` comma-joined `area_filter` bleed), query `input_boolean` + `front_door` for Front Door open/closed state, and add `domain_filter="lock"` for SwitchBot Lock Ultra status/control.

## [0.14.3-1] - 2026-12-20

### Added
- Bundled positive-only default Home Assistant voice assistant system prompt (`open-webui-slim/default_system_prompt.md`) tuned for small local models (`Qwen3.5` 4B/9B) with multi-room `mcp_ha_search` examples and `state_filter="on"`.
- Non-destructive startup seeder (`open-webui-slim/apply_default_prompt.py`) controlled by new add-on options `apply_default_system_prompt` (default `true`) and `overwrite_system_prompt` (default `false`); supports custom override at `/app/backend/data/default_system_prompt.md`.
- Unit test for `apply_default_prompt.py` in `.github/workflows/ci.yml`.

### Changed
- Bumped add-on packaging version to `0.14.3-1` (base image remains `ghcr.io/open-webui/open-webui:v0.14.3-slim`).
- Updated CI parity check and daily release bumper to compare base upstream semver (ignoring `-<rev>` add-on packaging suffixes).

## [0.14.3] - 2026-12-19

### Added
- Initial `ha-open-webui-addon` repository tracking official upstream [`open-webui/open-webui` `v0.14.3`](https://github.com/open-webui/open-webui/releases/tag/v0.14.3) using the low-RAM `:slim` image (`ghcr.io/open-webui/open-webui:v0.14.3-slim`).
- Custom `open-webui-slim/run.sh` using Python 3 stdlib (zero `jq` dependency, NUL-delimited safe exports, masked secret logging).
- Automated daily GitHub Actions version bumper (`.github/workflows/bump-open-webui.yml`) that verifies the GHCR `-slim` manifest before updating `build.yaml`, `config.yaml`, and both `CHANGELOG.md` files.
- CI validation workflow (`.github/workflows/ci.yml`) checking YAML syntax, `bash -n`, required docs/assets, PNG validity, and version parity.
- Apache-2.0 `LICENSE` with attribution to `lindehoff/addon-open-webui`.

### Fixed
- Overrode Docker's inherited upstream `HEALTHCHECK` with `open-webui-slim/healthcheck.py` (Python 3 stdlib, no `jq`) reading `/data/options.json` directly so custom ports stay `healthy` (`--start-period=60s`, fixes [`lindehoff/addon-open-webui#176`](https://github.com/lindehoff/addon-open-webui/issues/176)).
- Unified `PORT`, `WEBUI_PORT`, and `OPEN_WEBUI_PORT` fallback precedence in `open-webui-slim/run.sh` to use the effective configured port (matching `healthcheck.py`).
