#!/usr/bin/env python3
"""Step 11 (structural): score readable.md against docs/05 checklist."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

from readable_structure_checks import UI_STRUCTURAL_CHECKS  # noqa: E402

# Panel lint (100 pts): UI checks minus section-label weighting + explicit [Sx] rule
CHECKS = [
    (name, pts, fn)
    for name, pts, fn in UI_STRUCTURAL_CHECKS
    if name not in ("節ラベル（確認状態）", "3軸（信頼・先進・実用）")
] + [
    ("3軸サマリ（信頼・先進・実用）", 10, lambda t: "信頼性" in t and "先進性" in t and "実用性" in t),
    ("[Sx] 引用", 10, lambda t: bool(re.search(r"\[S\d+\]", t))),
]


def run(date_str: str) -> int:
    readable = ROOT / "drafts" / f"{date_str}-readable.md"
    if not readable.is_file():
        print(f"Missing {readable}")
        return 1
    text = readable.read_text(encoding="utf-8")
    rows = []
    total = 0
    max_pts = sum(c[1] for c in CHECKS)
    for name, pts, fn in CHECKS:
        ok = fn(text)
        got = pts if ok else 0
        total += got
        rows.append((name, pts, got, ok))
    pct = round(100 * total / max_pts)
    rec = "公開候補" if pct >= 90 else "軽微修正" if pct >= 80 else "追加調査" if pct >= 70 else "再生成"
    out_path = ROOT / "drafts" / f"{date_str}-quality-panel.md"
    lines = [
        f"# Quality panel (structural lint) — {date_str}",
        "",
        f"## Score: {total} / {max_pts} → **{pct}点**",
        f"## Recommendation: **{rec}**",
        "",
        "> Full 5-researcher review: run `quality-panel-reviewer` sub via Cursor when `CURSOR_API_KEY` is set.",
        "",
        "| Check | Max | Got | PASS |",
        "|-------|-----|-----|------|",
    ]
    for name, pts, got, ok in rows:
        lines.append(f"| {name} | {pts} | {got} | {'yes' if ok else 'no'} |")
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out_path} score={pct}")
    return 0 if pct >= 70 else 1


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    args = p.parse_args()
    sys.exit(run(args.date))


if __name__ == "__main__":
    main()