#!/usr/bin/env python3
"""Step 12: export context_only sources for third-party / secondary review."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(date_str: str) -> int:
    trusted = ROOT / "data" / "raw" / date_str / "sources-trusted.json"
    if not trusted.is_file():
        print(f"Missing {trusted}")
        return 1
    data = json.loads(trusted.read_text(encoding="utf-8"))
    ctx = data.get("context_only") or []
    lines = [
        f"# Third-party / secondary context — {date_str}",
        "",
        "These are **not** primary article citations. Use for background checks only.",
        "",
    ]
    for item in ctx:
        lines.append(f"## [{item.get('id')}] {item.get('title', '')}")
        lines.append(f"- URL: {item.get('url')}")
        lines.append(f"- snippet: {item.get('snippet', '')[:300]}")
        lines.append("")
    out = ROOT / "data" / "raw" / date_str / "third-party-context.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out} ({len(ctx)} items)")
    return 0


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    args = p.parse_args()
    sys.exit(run(args.date))


if __name__ == "__main__":
    main()