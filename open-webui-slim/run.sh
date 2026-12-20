#!/usr/bin/env bash
set -eo pipefail

OPTIONS_FILE="${OPTIONS_FILE:-/data/options.json}"
DRY_RUN="${DRY_RUN:-0}"

is_sensitive_key() {
    local key_upper
    key_upper="${1^^}"
    [[ "$key_upper" =~ (KEY|TOKEN|SECRET|PASS|AUTH) ]]
}

if [[ ! -f "$OPTIONS_FILE" ]]; then
    echo "ERROR: Options file not found: $OPTIONS_FILE" >&2
    exit 1
fi

user_defined_port=""
port_option=""

while IFS= read -r -d '' key && IFS= read -r -d '' value; do
    [[ -z "$key" ]] && continue

    if [[ "$key" == "__PORT_OPTION__" ]]; then
        port_option="$value"
        continue
    fi
    if [[ "$key" == "PORT" ]]; then
        user_defined_port="$value"
    fi

    if is_sensitive_key "$key"; then
        echo "Setting environment variable: ${key}=<REDACTED>"
    else
        echo "Setting environment variable: ${key}=${value}"
    fi
    export "${key}=${value}"
done < <(python3 - "$OPTIONS_FILE" <<'PY'
import json
import sys

with open(sys.argv[1], "r", encoding="utf-8") as fh:
    data = json.load(fh)

def emit(k: str, v: object) -> None:
    sys.stdout.buffer.write(k.encode("utf-8") + b"\0" + str(v).encode("utf-8") + b"\0")

port = data.get("port")
if port is not None and str(port) != "":
    emit("__PORT_OPTION__", port)

for k, v in data.items():
    if k in ("env_vars", "port", "apply_default_system_prompt", "overwrite_system_prompt", "default_system_prompt_file") or v is None:
        continue
    if isinstance(v, bool):
        emit(k, "true" if v else "false")
    else:
        emit(k, v)

for entry in data.get("env_vars") or []:
    name = entry.get("name", "")
    value = entry.get("value", "")
    if name:
        emit(name, value)
PY
)

effective_port="${user_defined_port:-$port_option}"
if [[ -n "$effective_port" ]]; then
    export PORT="$effective_port"
    export WEBUI_PORT="${WEBUI_PORT:-$effective_port}"
    export OPEN_WEBUI_PORT="${OPEN_WEBUI_PORT:-$effective_port}"
    echo "Using port: PORT=${PORT} (WEBUI_PORT=${WEBUI_PORT}, OPEN_WEBUI_PORT=${OPEN_WEBUI_PORT})"
fi

if [[ "$DRY_RUN" == "1" ]]; then
    echo "DRY_RUN=1: skipping apply_default_prompt.py and exec ./start.sh"
    exit 0
fi

python3 /apply_default_prompt.py &

cd /app/backend
exec ./start.sh
