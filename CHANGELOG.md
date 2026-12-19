# Changelog

All notable changes to this repository are documented in this file.

## [0.14.3] - 2026-12-19

### Added
- Initial `ha-open-webui-addon` repository tracking official upstream [`open-webui/open-webui` `v0.14.3`](https://github.com/open-webui/open-webui/releases/tag/v0.14.3) using the low-RAM `:slim` image (`ghcr.io/open-webui/open-webui:v0.14.3-slim`).
- Custom `open-webui-slim/run.sh` using Python 3 stdlib (zero `jq` dependency, NUL-delimited safe exports, masked secret logging).
- Automated daily GitHub Actions version bumper (`.github/workflows/bump-open-webui.yml`) that verifies the GHCR `-slim` manifest before updating `build.yaml`, `config.yaml`, and both `CHANGELOG.md` files.
- CI validation workflow (`.github/workflows/ci.yml`) checking YAML syntax, `bash -n`, required docs/assets, PNG validity, and version parity.
- Apache-2.0 `LICENSE` with attribution to `lindehoff/addon-open-webui`.
