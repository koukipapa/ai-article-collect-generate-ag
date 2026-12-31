#!/usr/bin/env python3
"""Canonical note.com draft URL per date (user-provided). Avoids re-creating drafts."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def target_path(date_str: str) -> Path:
    return ROOT / "drafts" / f"{date_str}-note-site-target.json"


def load(date_str: str) -> dict:
    p = target_path(date_str)
    if not p.is_file():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def edit_url(date_str: str) -> str:
    return (load(date_str).get("edit_url") or "").strip()


def body_synced(date_str: str) -> bool:
    return bool(load(date_str).get("body_synced"))


def save(date_str: str, data: dict) -> Path:
    p = target_path(date_str)
    merged = {**load(date_str), **data, "date": date_str}
    p.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return p


def upsert_after_push(date_str: str, *, edit_url: str, note_id: str, body_synced: bool) -> None:
    save(
        date_str,
        {
            "edit_url": edit_url,
            "note_id": note_id,
            "body_synced": body_synced,
            "source": "note_draft_push.py",
        },
    )


def mark_body_synced(date_str: str, synced: bool = True) -> None:
    save(date_str, {"body_synced": synced})