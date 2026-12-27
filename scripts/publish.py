#!/usr/bin/env python3
"""Atomic Build -> Verify -> Test -> Deploy pipeline for schoolopedia.com.

Usage:
  python scripts/publish.py              # Build, verify, test, and deploy live
  python scripts/publish.py --dry-run    # Build, verify, and test without deploying
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_step(label: str, cmd: list[str], env: dict[str, str]) -> None:
    print(f"\n==> {label}")
    res = subprocess.run(cmd, cwd=str(ROOT), env=env)
    if res.returncode != 0:
        raise SystemExit(f"FAILED at step '{label}' (exit code {res.returncode}). Deployment aborted.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build, verify, test, and deploy schoolopedia.com")
    parser.add_argument("--dry-run", action="store_true", help="Skip Cloudflare deployment")
    args = parser.parse_args()

    env = os.environ.copy()
    env["WRANGLER_HIDE_BANNER"] = "true"

    run_step("1/4 Building static site (dist/)", [sys.executable, "scripts/build.py"], env)
    run_step("2/4 Verifying HTML, links, JSON-LD & GEO", [sys.executable, "scripts/verify.py"], env)
    run_step("3/4 Running verifier & database tests", [sys.executable, "scripts/test_schoolopedia.py"], env)

    if args.dry_run:
        print("\nDry run complete. Skipping Cloudflare deployment.")
        return 0

    wrangler = shutil.which("wrangler.cmd") or shutil.which("wrangler")
    if not wrangler:
        raise SystemExit("ERROR: wrangler CLI not found in PATH. Install via: npm install -g wrangler")

    run_step("4/4 Deploying to live schoolopedia.com (Cloudflare)", [wrangler, "deploy"], env)
    print("\nSUCCESS: Live website https://schoolopedia.com/ is updated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
