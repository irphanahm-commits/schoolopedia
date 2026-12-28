#!/usr/bin/env python3
"""Slow-connection-proof Cloudflare Worker deployer for schoolopedia.com.

Features:
- Stages dist/, src/worker.js, and wrangler.jsonc onto fast local SSD (never uploads from Google Drive FUSE).
- Forces IPv4 DNS order (avoids Windows IPv6 UND_ERR_CONNECT_TIMEOUT stalls).
- Pre-flight checks api.cloudflare.com reachability before running Wrangler.
- Prints exact payload size in MB and retries cleanly with backoff (Wrangler skips already-uploaded SHA-256 hashes).
- Supports --no-stage if dist/ is already copied to SSD.

Usage:
  python scripts/deploy_slow.py
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_STAGE = Path(
    r"C:\Users\Chemaf\.gemini\antigravity\brain\0acdf76e-efd5-4582-8b60-a1ddbdaf6c88\scratch\deploy_stage"
)


def dir_stats(folder: Path) -> tuple[int, float]:
    files = 0
    total = 0
    for p in folder.rglob("*"):
        if p.is_file():
            files += 1
            total += p.stat().st_size
    return files, total / (1024 * 1024)


def check_cloudflare_reachable(timeout: int = 8) -> bool:
    req = urllib.request.Request(
        "https://api.cloudflare.com/client/v4/user/tokens/verify",
        headers={"User-Agent": "SchoolopediaDeploy/1.0"},
    )
    try:
        urllib.request.urlopen(req, timeout=timeout)
        return True
    except urllib.error.HTTPError:
        # 400/401/403 proves Cloudflare API is reachable over TLS
        return True
    except Exception:
        return False


def stage_to_ssd(stage: Path) -> None:
    (stage / "src").mkdir(parents=True, exist_ok=True)
    for rel in ("wrangler.jsonc", "src/worker.js"):
        src = ROOT / rel
        dst = stage / rel
        dst.write_bytes(src.read_bytes())
    rc = subprocess.run(
        ["robocopy", str(ROOT / "dist"), str(stage / "dist"), "/MIR", "/MT:16", "/NFL", "/NDL", "/NJH", "/NJS", "/NC", "/NS"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if rc.returncode >= 8:
        raise RuntimeError(f"robocopy failed with exit code {rc.returncode}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", type=Path, default=DEFAULT_STAGE)
    parser.add_argument("--no-stage", action="store_true")
    parser.add_argument("--attempts", type=int, default=6)
    args = parser.parse_args()

    if not args.no_stage:
        print("Staging dist/ and Worker onto local SSD...")
        stage_to_ssd(args.stage)

    f_count, mb = dir_stats(args.stage / "dist")
    print(f"Staged payload: {f_count} files | {mb:.1f} MB raw")

    env = os.environ.copy()
    env["NODE_OPTIONS"] = "--dns-result-order=ipv4first"

    for attempt in range(1, args.attempts + 1):
        print(f"\n--- Deploy attempt {attempt}/{args.attempts} ---")
        if not check_cloudflare_reachable(timeout=8):
            wait_s = min(60, 10 * attempt)
            print(f"Cloudflare API unreachable; waiting {wait_s}s before retry...")
            time.sleep(wait_s)
            continue

        proc = subprocess.run(
            ["wrangler.cmd", "deploy", "--keep-vars"],
            cwd=str(args.stage),
            env=env,
        )
        if proc.returncode == 0:
            print("\nSUCCESS: Deployed live to https://schoolopedia.com/")
            return 0

        wait_s = min(90, 15 * attempt)
        print(f"Attempt {attempt} exited with {proc.returncode}. Waiting {wait_s}s before incremental retry...")
        time.sleep(wait_s)

    print("\nFAILED after all retries. Tip: push to GitHub so GitHub Actions deploys at datacenter speed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
