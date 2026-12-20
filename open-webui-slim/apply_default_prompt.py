#!/usr/bin/env python3
"""Seed Open WebUI user.settings.ui.system from a default Markdown prompt.

Safe for both fresh installs and upgrades:
- Waits until webui.db and the `user` table exist (with at least one user).
- Only sets `settings.ui.system` when empty unless `overwrite_system_prompt` is true.
- Supports overriding the bundled `/default_system_prompt.md` by placing a custom
  file at `/app/backend/data/default_system_prompt.md` (or setting PROMPT_FILE).
"""

import json
import os
import sqlite3
import sys
import time


def load_options(options_file: str) -> dict:
    if not os.path.isfile(options_file):
        return {}
    with open(options_file, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return data if isinstance(data, dict) else {}


def resolve_prompt_text(prompt_file_override: str | None = None) -> tuple[str, str]:
    candidates = []
    if prompt_file_override:
        candidates.append(prompt_file_override)
    env_override = os.environ.get("DEFAULT_SYSTEM_PROMPT_FILE", "").strip()
    if env_override:
        candidates.append(env_override)
    candidates.extend([
        "/app/backend/data/default_system_prompt.md",
        "/default_system_prompt.md",
    ])
    for path in candidates:
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as fh:
                text = fh.read().strip()
            if text:
                return path, text
    return "", ""


def seed_database(db_path: str, prompt_text: str, overwrite: bool = False) -> int:
    """Update user.settings.ui.system in webui.db. Returns count of updated rows."""
    if not os.path.isfile(db_path):
        return 0
    conn = sqlite3.connect(db_path, timeout=15)
    try:
        cur = conn.cursor()
        tables = {
            row[0]
            for row in cur.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        if "user" not in tables:
            return 0

        rows = cur.execute("SELECT id, settings FROM user").fetchall()
        if not rows:
            return 0

        updated = 0
        now = int(time.time())
        for uid, raw_settings in rows:
            try:
                settings = json.loads(raw_settings) if raw_settings else {}
            except (TypeError, ValueError):
                settings = {}
            if not isinstance(settings, dict):
                settings = {}
            ui = settings.get("ui")
            if not isinstance(ui, dict):
                ui = {}
                settings["ui"] = ui
            existing = str(ui.get("system") or "").strip()
            if existing and not overwrite:
                continue
            if existing == prompt_text:
                continue
            ui["system"] = prompt_text
            cur.execute(
                "UPDATE user SET settings=?, updated_at=? WHERE id=?",
                (json.dumps(settings), now, uid),
            )
            updated += 1
        if updated:
            conn.commit()
        return updated
    finally:
        conn.close()


def has_users(db_path: str) -> bool:
    if not os.path.isfile(db_path):
        return False
    conn = sqlite3.connect(db_path, timeout=10)
    try:
        cur = conn.cursor()
        tables = {
            row[0]
            for row in cur.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        if "user" not in tables:
            return False
        count = cur.execute("SELECT count(*) FROM user").fetchone()[0]
        return count > 0
    except sqlite3.Error:
        return False
    finally:
        conn.close()


def main() -> int:
    options_file = os.environ.get("OPTIONS_FILE", "/data/options.json")
    db_path = os.environ.get("WEBUI_DB_PATH", "/app/backend/data/webui.db")
    max_wait = int(os.environ.get("PROMPT_SEED_MAX_WAIT", "120"))
    wait_interval = float(os.environ.get("PROMPT_SEED_INTERVAL", "2"))

    opts = load_options(options_file)
    if opts.get("apply_default_system_prompt", True) is False:
        print("apply_default_prompt: disabled by option apply_default_system_prompt=false")
        return 0

    overwrite = bool(opts.get("overwrite_system_prompt", False))
    prompt_path, prompt_text = resolve_prompt_text(
        str(opts.get("default_system_prompt_file") or "").strip() or None
    )
    if not prompt_text:
        print("apply_default_prompt: no non-empty default system prompt file found; skipping.")
        return 0

    deadline = time.monotonic() + max_wait
    while not has_users(db_path):
        if time.monotonic() >= deadline:
            print(f"apply_default_prompt: timed out waiting for users in {db_path}; skipping.")
            return 0
        time.sleep(wait_interval)

    updated = seed_database(db_path, prompt_text, overwrite=overwrite)
    print(
        f"apply_default_prompt: source={prompt_path} chars={len(prompt_text)} "
        f"overwrite={overwrite} updated_users={updated}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
