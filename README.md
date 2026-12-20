# HA Open WebUI (Slim) Add-on

Custom Home Assistant OS add-on repository tracking official upstream [`open-webui/open-webui`](https://github.com/open-webui/open-webui) **`:slim`** releases with automated daily GitHub Actions version bumps, so Home Assistant displays native Update badges with pre-update backups.

## Architecture

- Builds directly `FROM ghcr.io/open-webui/open-webui:vX.Y.Z-slim` (`amd64` and `aarch64`) with a minimal `run.sh` entrypoint wrapper.
- Drops bundled PyTorch, local Whisper, and `SentenceTransformers` (~1 GB smaller image, ~300–350 MiB idle RAM) — pair with external inference engines (e.g., OpenVINO Model Server / Ollama) and HA's standalone Piper/Whisper add-ons.
- Runs with `host_network: true`, overrides Docker's inherited `HEALTHCHECK` via `healthcheck.py` (reads `/data/options.json` directly so custom ports report `healthy` without `jq`), and maps `addon_config` → `/app/backend/data` (`webui.db`, `uploads/`, `vector_db/`), included automatically in HA backups.
- A daily GitHub Actions workflow (`.github/workflows/bump-open-webui.yml`) checks the latest stable `open-webui/open-webui` release, verifies the `<tag>-slim` manifest exists on GHCR, updates `build.yaml`, `config.yaml`, and both `CHANGELOG.md` files, and commits to `main`.

## File Layout

```text
.
├── .github/workflows/
│   ├── bump-open-webui.yml   # Daily upstream release watcher & auto-bumper
│   └── ci.yml                # YAML, shell, asset, and version-parity validation
├── .gitattributes            # Enforces LF line endings (PNG binary)
├── .gitignore
├── CHANGELOG.md              # Repository changelog
├── LICENSE                   # Apache-2.0
├── README.md                 # This file
├── repository.yaml           # HA Add-on repository manifest
└── open-webui-slim/
    ├── CHANGELOG.md          # HA Add-on Store release notes
    ├── DOCS.md               # HA Add-on Store Documentation tab
    ├── Dockerfile            # Thin wrapper over upstream :slim image
    ├── apply_default_prompt.py # Non-destructive default user system prompt seeder
    ├── build.yaml            # Pinned GHCR :vX.Y.Z-slim base images (amd64/aarch64)
    ├── config.yaml           # HA Add-on manifest, slug, options & schema
    ├── default_system_prompt.md # Bundled positive-only HA voice assistant prompt
    ├── healthcheck.py        # Custom-port-aware Docker HEALTHCHECK (no jq)
    ├── icon.png              # HA Add-on icon
    ├── logo.png              # HA Add-on logo
    └── run.sh                # Python-based /data/options.json env loader (no jq)
```

## Configuration Options (`open-webui-slim/config.yaml`)

| Option | Default | Schema | Description |
| :--- | :--- | :--- | :--- |
| `port` | `8080` | `port` | Listening port (`host_network: true`). Sets `PORT` (unless overridden in `env_vars`), `WEBUI_PORT`, and `OPEN_WEBUI_PORT`. |
| `apply_default_system_prompt` | `true` | `bool` | Seeds `user.settings.ui.system` from `/app/backend/data/default_system_prompt.md` (if present) or bundled `default_system_prompt.md` whenever empty. |
| `overwrite_system_prompt` | `false` | `bool` | When `true`, overwrites existing non-empty `user.settings.ui.system` values on startup. |
| `env_vars` | `[]` | `list[{name: ^[A-Z0-9_]+$, value: str}]` | Arbitrary Open WebUI environment variables. Values for keys matching `KEY`, `TOKEN`, `SECRET`, `PASS`, or `AUTH` are redacted in logs. |

### Optional Environment Variables

| Env Var | Example | Purpose |
| :--- | :--- | :--- |
| `PORT` | `"8081"` | Explicit override for the `port` option |
| `AIOHTTP_CLIENT_TIMEOUT` | `"180"` | HTTP client timeout (seconds) for slow local LLMs |
| `OPENAI_API_TIMEOUT` | `"180"` | OpenAI-compatible backend timeout (seconds) |
| `TOOL_TIMEOUT` | `"180"` | MCP / tool call execution timeout (seconds) |
| `AIOHTTP_CLIENT_STREAM_IDLE_TIMEOUT` | `"180"` | Streaming idle timeout (seconds) |
| `AIOHTTP_CLIENT_TIMEOUT_TOOL_SERVER` | `"180"` | External tool server timeout (seconds) |
| `RAG_EMBEDDING_ENGINE` | `"openai"` | Offload future RAG embeddings off `:slim` |

## Setup & Usage

1. In Home Assistant: **Settings → Apps (Add-ons) → App Store → `⋮` → Repositories**.
2. Add repository URL:
   ```text
   https://github.com/kali-777/ha-open-webui-addon
   ```
3. Install **Open WebUI (Slim)** (`slug: open_webui_slim`), set `port` and `env_vars` (see `open-webui-slim/DOCS.md`), and start.
4. Connect backends inside Open WebUI UI:
   - **OVMS / OpenAI API:** `http://<host>:8000/v1` (API Type: `Chat Completions`, Provider: `Default`)
   - **SearXNG (same HAOS host):** `http://127.0.0.1:8899/search?q=<query>&format=json`

### Local Validation

```bash
bash -n open-webui-slim/run.sh
python3 -m py_compile open-webui-slim/healthcheck.py open-webui-slim/apply_default_prompt.py
python3 -c "import glob, yaml; [yaml.safe_load(open(p)) for p in glob.glob('**/*.y*ml', recursive=True)]"
DRY_RUN=1 OPTIONS_FILE=/tmp/mock_options.json ./open-webui-slim/run.sh
OPTIONS_FILE=/tmp/mock_options.json python3 open-webui-slim/healthcheck.py --print-port
```

## Automated Upstream Updates

`.github/workflows/bump-open-webui.yml` runs daily at `06:00 UTC` (and supports manual `workflow_dispatch`):

1. Queries `https://api.github.com/repos/open-webui/open-webui/releases/latest` (stable releases only).
2. Compares the release version against `open-webui-slim/config.yaml`.
3. Checks GHCR manifest existence for `ghcr.io/open-webui/open-webui:<tag>-slim` (`HTTP 200`).
4. Updates `open-webui-slim/build.yaml`, `open-webui-slim/config.yaml`, `CHANGELOG.md`, and `open-webui-slim/CHANGELOG.md`, validates YAML, commits, and pushes to `main`.

## Attribution & License

Licensed under the [Apache License 2.0](LICENSE). Add-on wrapper design and icons adapted from [`lindehoff/addon-open-webui`](https://github.com/lindehoff/addon-open-webui) (Apache-2.0) to track [`open-webui/open-webui`](https://github.com/open-webui/open-webui) `:slim` images.
