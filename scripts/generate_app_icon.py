#!/usr/bin/env python3
"""Generate macOS AppIcon.icns for desktop app (requires Pillow)."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "desktop-app" / "Contents" / "Resources"
ICONSET = OUT_DIR / "AppIcon.iconset"
# デスクトップの .png は起動できないため、プレビューは Resources のみ（.app が起動用）
DESKTOP_ICON = OUT_DIR / "AppIcon-preview.png"

# Apple iconset filenames -> pixel size
ICON_SIZES = [
    ("icon_16x16.png", 16),
    ("icon_16x16@2x.png", 32),
    ("icon_32x32.png", 32),
    ("icon_32x32@2x.png", 64),
    ("icon_128x128.png", 128),
    ("icon_128x128@2x.png", 256),
    ("icon_256x256.png", 256),
    ("icon_256x256@2x.png", 512),
    ("icon_512x512.png", 512),
    ("icon_512x512@2x.png", 1024),
]

# High-contrast palette (visible in Dock / Desktop small sizes)
BG_TOP = (255, 95, 46)  # vivid orange
BG_BOT = (168, 45, 226)  # vivid purple
RING = (255, 252, 240, 255)
TEXT = (255, 255, 255, 255)
TEXT_STROKE = (20, 12, 48, 255)
ACCENT = (255, 230, 64, 255)


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def draw_icon(size: int):
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    for y in range(size):
        t = y / max(1, size - 1)
        r = int(_lerp(BG_TOP[0], BG_BOT[0], t))
        g = int(_lerp(BG_TOP[1], BG_BOT[1], t))
        b = int(_lerp(BG_TOP[2], BG_BOT[2], t))
        for x in range(size):
            px[x, y] = (r, g, b, 255)

    d = ImageDraw.Draw(img)
    margin = size // 14
    radius = size // 4
    ring = max(3, size // 32)
    d.rounded_rectangle(
        [margin, margin, size - margin, size - margin],
        radius=radius,
        outline=RING,
        width=ring,
    )
    inner_m = margin + ring + max(2, size // 64)
    d.rounded_rectangle(
        [inner_m, inner_m, size - inner_m, size - inner_m],
        radius=max(4, radius - ring),
        fill=(0, 0, 0, 55),
    )

    font_size = max(14, int(size * 0.36))
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", font_size)
    except Exception:
        font = ImageFont.load_default()
    text = "AG"
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (size - tw) / 2
    ty = (size - th) / 2 - size * 0.08
    stroke = max(2, size // 48)
    for ox, oy in (
        (-stroke, 0),
        (stroke, 0),
        (0, -stroke),
        (0, stroke),
        (-stroke, -stroke),
        (stroke, stroke),
        (-stroke, stroke),
        (stroke, -stroke),
    ):
        d.text((tx + ox, ty + oy), text, fill=TEXT_STROKE, font=font)
    d.text((tx, ty), text, fill=TEXT, font=font)

    bar_h = max(3, size // 28)
    y0 = int(size * 0.72)
    for i, wfrac in enumerate((0.55, 0.72, 0.48)):
        y = y0 + i * int(size * 0.062)
        x0 = int(size * (0.5 - wfrac / 2))
        x1 = int(size * (0.5 + wfrac / 2))
        d.rounded_rectangle([x0, y, x1, y + bar_h], radius=bar_h // 2, fill=ACCENT)

    d.ellipse(
        [
            int(size * 0.78),
            int(size * 0.14),
            int(size * 0.92),
            int(size * 0.28),
        ],
        fill=(80, 255, 160, 255),
        outline=(255, 255, 255, 220),
        width=max(1, size // 128),
    )

    return img


def main() -> int:
    try:
        from PIL import Image  # noqa: F401
    except ImportError:
        print("Install Pillow: pip install Pillow", file=sys.stderr)
        return 1

    if ICONSET.exists():
        shutil.rmtree(ICONSET)
    ICONSET.mkdir(parents=True, exist_ok=True)

    master_1024 = None
    for name, px in ICON_SIZES:
        im = draw_icon(px)
        im.save(ICONSET / name)
        if px == 1024:
            master_1024 = im

    icns = OUT_DIR / "AppIcon.icns"
    subprocess.run(["iconutil", "-c", "icns", str(ICONSET), "-o", str(icns)], check=True)
    print(f"Wrote {icns}")

    if master_1024 is not None:
        master_1024.save(DESKTOP_ICON)
        print(f"Wrote {DESKTOP_ICON}")

    return 0


if __name__ == "__main__":
    sys.exit(main())