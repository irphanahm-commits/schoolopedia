#!/usr/bin/env python3
"""Auto-watch workspace source files and automatically deploy verified updates to schoolopedia.com."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WATCH_DIRS = [ROOT / "data", ROOT / "assets", ROOT / "scripts"]
WATCH_FILES = [ROOT / "wrangler.jsonc"]
IGNORE_SUFFIXES = (".db", ".db-shm", ".db-wal", ".pyc", ".log")
IGNORE_NAMES = {".admin-key", "__pycache__"}

POLL_INTERVAL_SEC = 1.5
DEBOUNCE_SEC = 3.0


def snapshot() -> dict[str, float]:
    state: dict[str, float] = {}
    for f in WATCH_FILES:
        if f.is_file():
            state[str(f)] = f.stat().st_mtime
    for d in WATCH_DIRS:
        if not d.exists():
            continue
        for p in d.rglob("*"):
            if not p.is_file():
                continue
            if any(part in IGNORE_NAMES for part in p.parts):
                continue
            if p.name.endswith(IGNORE_SUFFIXES) or p.name in IGNORE_NAMES:
                continue
            # Avoid watching self-restarts on temporary editor backups
            if p.name.endswith("~") or p.name.startswith("."):
                continue
            state[str(p)] = p.stat().st_mtime
    return state


def run_publish() -> None:
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n[{ts}] Change detected -> running scripts/publish.py ...")
    res = subprocess.run([sys.executable, str(ROOT / "scripts" / "publish.py")], cwd=str(ROOT))
    if res.returncode == 0:
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Live deploy finished cleanly. Watching for next update...")
    else:
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Publish failed (code {res.returncode}). Fix error and save to retry.")


def main() -> None:
    print(f"Watching {ROOT} (data/, assets/, scripts/, wrangler.jsonc) for updates...")
    print("Every verified change will automatically deploy to https://schoolopedia.com/. Press Ctrl+C to stop.")
    last_state = snapshot()
    pending_since: float | None = None

    try:
        while True:
            time.sleep(POLL_INTERVAL_SEC)
            cur = snapshot()
            if cur != last_state:
                last_state = cur
                pending_since = time.monotonic()
            elif pending_since is not None and (time.monotonic() - pending_since) >= DEBOUNCE_SEC:
                pending_since = None
                run_publish()
                last_state = snapshot()
    except KeyboardInterrupt:
        print("\nAuto-deploy watcher stopped.")


if __name__ == "__main__":
    main()
