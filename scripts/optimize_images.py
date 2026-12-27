#!/usr/bin/env python3
"""Optimize full-size campus/hero WebPs and generate responsive 400w card thumbs and 140w table minis."""

from __future__ import annotations

import io
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "assets" / "images"
THUMBS_DIR = IMG_DIR / "thumbs"
MINI_DIR = IMG_DIR / "mini"


def save_smaller_webp(im: Image.Image, dest: Path, quality: int) -> int:
    dest.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    im.save(buf, format="WEBP", quality=quality, method=6)
    data = buf.getvalue()
    dest.write_bytes(data)
    return len(data)


def resize_to_width(im: Image.Image, target_w: int) -> Image.Image:
    w, h = im.size
    if w <= target_w:
        return im.copy()
    new_h = max(1, round(h * (target_w / w)))
    return im.resize((target_w, new_h), Image.Resampling.LANCZOS)


def main() -> None:
    targets: list[Path] = sorted(
        list(IMG_DIR.glob("*.webp")) + list((IMG_DIR / "schools").glob("*.webp"))
    )
    orig_bytes = 0
    opt_bytes = 0
    thumb_bytes = 0
    mini_bytes = 0
    recompressed = 0

    for src in targets:
        rel = src.relative_to(IMG_DIR)
        raw_size = src.stat().st_size
        orig_bytes += raw_size

        with Image.open(src) as im:
            rgb = im.convert("RGB")
            buf = io.BytesIO()
            rgb.save(buf, format="WEBP", quality=74, method=6)
            opt_data = buf.getvalue()
            if len(opt_data) < raw_size * 0.96:
                src.write_bytes(opt_data)
                opt_bytes += len(opt_data)
                recompressed += 1
            else:
                opt_bytes += raw_size

            thumb_w = 640 if rel.name == "hero-campus.webp" else 400
            thumb_im = resize_to_width(rgb, thumb_w)
            thumb_bytes += save_smaller_webp(thumb_im, THUMBS_DIR / rel, quality=72)

            mini_im = resize_to_width(rgb, 140)
            mini_bytes += save_smaller_webp(mini_im, MINI_DIR / rel, quality=68)

    print(
        f"Optimized {len(targets)} images ({recompressed} full WebPs recompressed): "
        f"full {orig_bytes/1024:.1f} KB -> {opt_bytes/1024:.1f} KB | "
        f"400w thumbs total {thumb_bytes/1024:.1f} KB ({thumb_bytes/max(1,len(targets))/1024:.1f} KB avg) | "
        f"140w minis total {mini_bytes/1024:.1f} KB ({mini_bytes/max(1,len(targets))/1024:.1f} KB avg)"
    )


if __name__ == "__main__":
    main()
