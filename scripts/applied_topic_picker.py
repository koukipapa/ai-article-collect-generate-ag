#!/usr/bin/env python3
"""S2: Pick up to N applied-article topics from scraped sources.json."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRAPE_CFG = ROOT / "config" / "scrape-targets.yaml"

try:
    import yaml
except ImportError:
    yaml = None


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"))
    args = p.parse_args()

    src_path = ROOT / "data" / "raw" / args.date / "sources.json"
    if not src_path.is_file():
        raise SystemExit(f"missing {src_path} — run: make scrape")

    data = json.loads(src_path.read_text(encoding="utf-8"))
    max_n = 5
    if yaml and SCRAPE_CFG.is_file():
        cfg = yaml.safe_load(SCRAPE_CFG.read_text(encoding="utf-8"))
        max_n = int((cfg.get("applied_production") or {}).get("max_applied_drafts_per_day") or 5)

    pool = list(data.get("items") or []) + list(data.get("context_and_competitor") or [])
    pool.sort(key=lambda x: (0 if x.get("channel") in ("note", "zenn") else 1, x.get("title") or ""))

    lines = [
        f"# Applied topics — {args.date}",
        "",
        f"Max drafts: **{max_n}** (from `scrape-targets.yaml`)",
        "",
        "| # | Channel | [Sx/Cx] | Title | Applied angle (writer fills) |",
        "|---|---------|---------|-------|------------------------------|",
    ]
    applied_dir = ROOT / "drafts" / args.date / "applied"
    applied_dir.mkdir(parents=True, exist_ok=True)

    for i, item in enumerate(pool[:max_n], start=1):
        sid = item.get("id") or f"?"
        ch = item.get("channel") or "?"
        title = (item.get("title") or "").replace("|", "/")[:80]
        url = item.get("url") or ""
        angle = {
            "vendor_hp": "公式を読んだうえで、自プロジェクトへの当てはめ [AP]",
            "github": "リリース／変更を試す手順 [AP]",
            "zenn": "国内解説との差分・補足 [AP]（単独断定禁止）",
            "note": "シリーズ差分・次回予告の素材 [AP]",
        }.get(ch, "応用メモ [AP]")
        lines.append(f"| {i} | {ch} | {sid} | {title} | {angle} |")
        stub = applied_dir / f"applied-{i:02d}-topic.md"
        stub.write_text(
            f"# Applied draft stub {i}\n\n"
            f"- **Source:** [{sid}] {title}\n"
            f"- **URL:** {url}\n"
            f"- **Channel:** {ch}\n\n"
            "## Facts ([Sx] only)\n\n（applied-article-writer が執筆）\n\n"
            "## Application ([AP])\n\n（所感・手順・自分の環境）\n",
            encoding="utf-8",
        )

    out = ROOT / "drafts" / f"{args.date}-applied-topics.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out} and {min(len(pool), max_n)} stubs under {applied_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()