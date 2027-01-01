#!/usr/bin/env python3
"""Move prior run artifacts for a date into drafts/_archive (reset = clean slate)."""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def archive_for_date(date_str: str) -> dict:
    """Relocate dated drafts/audits so UI and new runs do not see stale PASS files."""
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest = ROOT / "drafts" / "_archive" / date_str / ts
    dest.mkdir(parents=True, exist_ok=True)
    moved: list[str] = []

    drafts = ROOT / "drafts"
    for p in sorted(drafts.glob(f"{date_str}-*")):
        if not p.is_file():
            continue
        target = dest / p.name
        shutil.move(str(p), str(target))
        moved.append(f"drafts/{p.name}")

    applied_dir = drafts / date_str
    if applied_dir.is_dir():
        shutil.move(str(applied_dir), str(dest / "applied"))
        moved.append(f"drafts/{date_str}/")

    audit = ROOT / "audits" / f"{date_str}-report.md"
    if audit.is_file():
        shutil.move(str(audit), str(dest / audit.name))
        moved.append(f"audits/{audit.name}")

    raw_dir = ROOT / "data" / "raw" / date_str
    if raw_dir.is_dir():
        shutil.move(str(raw_dir), str(dest / "raw"))
        moved.append(f"data/raw/{date_str}/")

    manifest = {
        "date": date_str,
        "archived_at": ts,
        "paths": moved,
        "note": "一気通貫の新規実行用に退避。必要ならこのフォルダから復元してください。",
    }
    (dest / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "archived": bool(moved),
        "count": len(moved),
        "archive_dir": str(dest.relative_to(ROOT)),
        "paths": moved,
    }