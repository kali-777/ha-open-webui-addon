#!/usr/bin/env python3
"""Docker HEALTHCHECK helper for Open WebUI (Slim) HAOS add-on.

Reads the effective configured port from /data/options.json so healthchecks
match run.sh even when a non-default port is configured (fixes
lindehoff/addon-open-webui#176). Uses Python 3 stdlib only (no jq required).
"""

import json
import os
import sys
import urllib.error
import urllib.request


def resolve_port(options_file: str) -> str:
    if os.path.isfile(options_file):
        with open(options_file, "r", encoding="utf-8") as fh:
            data = json.load(fh)

        env_port = ""
        for entry in data.get("env_vars") or []:
            if isinstance(entry, dict) and entry.get("name") == "PORT":
                val = str(entry.get("value", "")).strip()
                if val:
                    env_port = val
        if env_port:
            return env_port

        port_opt = data.get("port")
        if port_opt is not None and str(port_opt).strip():
            return str(port_opt).strip()

    return os.environ.get("PORT", "8080").strip() or "8080"


def main() -> int:
    options_file = os.environ.get("OPTIONS_FILE", "/data/options.json")
    try:
        port = resolve_port(options_file)
    except (OSError, ValueError, TypeError) as exc:
        print(f"healthcheck: failed to read {options_file}: {exc}", file=sys.stderr)
        return 1

    if "--print-port" in sys.argv[1:]:
        print(port)
        return 0

    url = os.environ.get("HEALTHCHECK_URL") or f"http://127.0.0.1:{port}/health"
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            if resp.status != 200:
                print(f"healthcheck: {url} returned HTTP {resp.status}", file=sys.stderr)
                return 1
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        print(f"healthcheck: probe failed for {url}: {exc}", file=sys.stderr)
        return 1

    if isinstance(payload, dict) and payload.get("status") is True:
        return 0

    print(f"healthcheck: unexpected payload from {url}: {payload!r}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
