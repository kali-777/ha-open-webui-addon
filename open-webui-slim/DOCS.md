# Open WebUI (Slim)

## Overview

Home Assistant OS add-on wrapping the official upstream **`ghcr.io/open-webui/open-webui:vX.Y.Z-slim`** image (`amd64` and `aarch64`).

The `:slim` variant drops bundled PyTorch, local Whisper, and `SentenceTransformers`, reducing disk usage by ~1 GB and idle RAM to ~300–350 MiB while keeping full chat, OpenAI-compatible API, MCP tool server, and SearXNG web search support.

## Installation

1. In Home Assistant, open **Settings → Apps (Add-ons) → App Store**.
2. Click the three dots (`⋮`) → **Repositories**.
3. Add `https://github.com/kali-777/ha-open-webui-addon`.
4. Select **Open WebUI (Slim)** and click **Install**.
5. Configure options below and start the app.

## Configuration Options

| Option | Default | Description |
| :--- | :--- | :--- |
| `port` | `8080` | TCP port Open WebUI binds to (`host_network: true`). Automatically sets `PORT`, `WEBUI_PORT`, and `OPEN_WEBUI_PORT` to the effective port (honoring any explicit `PORT` in `env_vars`). The custom Docker `HEALTHCHECK` (`healthcheck.py`, `start-period=60s`) reads `/data/options.json` directly so non-default ports stay `healthy`. |
| `apply_default_system_prompt` | `true` | Seeds `user.settings.ui.system` from `/app/backend/data/default_system_prompt.md` (optional override) or the bundled `default_system_prompt.md` when a user's system prompt is empty. |
| `overwrite_system_prompt` | `false` | Set `true` to replace existing non-empty user system prompts with the default prompt on startup. |
| `env_vars` | `[]` | List of `{ name, value }` environment variables passed into Open WebUI. Values for keys containing `KEY`, `TOKEN`, `SECRET`, `PASS`, or `AUTH` are redacted in startup logs. |

### Example: Timeouts for Local LLM / MCP

```yaml
port: 8080
env_vars:
  - name: AIOHTTP_CLIENT_TIMEOUT
    value: "180"
  - name: OPENAI_API_TIMEOUT
    value: "180"
  - name: TOOL_TIMEOUT
    value: "180"
  - name: AIOHTTP_CLIENT_STREAM_IDLE_TIMEOUT
    value: "180"
  - name: AIOHTTP_CLIENT_TIMEOUT_TOOL_SERVER
    value: "180"
```

## Integrations

- **OpenVINO Model Server (OVMS) / OpenAI-compatible Endpoint:** Add `http://<ovms-host>:8000/v1` under **Admin → Settings → Connections → OpenAI API** with **API Type: `Chat Completions`** and **Provider: `Default`**.
- **SearXNG Web Search (Same HAOS Host):** Because this add-on runs with `host_network: true`, reach a host-published SearXNG add-on via loopback rather than Docker DNS:
  - Query URL: `http://127.0.0.1:8899/search?q=<query>&format=json`
- **Future RAG / Embeddings (Obsidian / Notion):** Leave local embeddings disabled on `:slim`, or point Open WebUI to an external embedding API via `RAG_EMBEDDING_ENGINE=openai` (plus `RAG_OPENAI_API_BASE_URL`, `RAG_OPENAI_API_KEY`, and `RAG_EMBEDDING_MODEL`).

## Persistent Data & Backups

Data is mapped via `addon_config` to `/app/backend/data` (containing `webui.db`, `uploads/`, and `vector_db/`), so it is automatically included in Home Assistant backups.
