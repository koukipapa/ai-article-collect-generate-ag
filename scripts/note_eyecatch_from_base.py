#!/usr/bin/env python3
"""Build note eyecatch PNG (1280x670) from shared base art + title overlay."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BASE = (
    Path.home()
    / ".cursor/projects/Users-apple-Projects-ai-article-collect-generate-ag/assets/note-echo-tonari-eyecatch-v1.jpg"
)
BRANDING = ROOT / "drafts" / "note-branding"
DESKTOP = Path.home() / "Desktop"


def _fonts():
    for path, size in (
        ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 34),
        ("/System/Library/Fonts/Hiragino Sans GB.ttc", 34),
        ("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", 28),
    ):
        try:
            return (
                ImageFont.truetype(path, size),
                ImageFont.truetype(path, max(20, size - 10)),
            )
        except OSError:
            continue
    d = ImageFont.load_default()
    return d, d


def render(base: Path, title: str, subtitle: str, out: Path) -> None:
    im = Image.open(base).convert("RGB").resize((1280, 670), Image.Resampling.LANCZOS)
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.rectangle([0, 520, 1280, 670], fill=(12, 20, 36, 200))
    font_l, font_s = _fonts()
    d.text((48, 548), title, fill=(255, 255, 255), font=font_l)
    d.text((48, 598), subtitle, fill=(255, 210, 160), font=font_s)
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB").save(out, "PNG", optimize=True)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--episode", type=int, required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--subtitle", required=True)
    p.add_argument("--slug", default="", help="filename slug e.g. ep2-qubot")
    p.add_argument("--base", type=Path, default=DEFAULT_BASE)
    args = p.parse_args()
    slug = args.slug or f"ep{args.episode}"
    name = f"note-echo-tonari-eyecatch-{slug}-1280x670.png"
    primary = BRANDING / name
    render(args.base, args.title, args.subtitle, primary)
    print(primary)
    desktop_dest = DESKTOP / name
    try:
        shutil.copy2(primary, desktop_dest)
        print(desktop_dest)
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())