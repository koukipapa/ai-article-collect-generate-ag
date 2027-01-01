#!/usr/bin/env python3
"""推敲・仕上げ時の差分保護: readable 由来の必須フレーズを note 稿へ復元。"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

SID_TAG = re.compile(r"\[S(\d+)\]")


def _guard_config() -> list[dict[str, Any]]:
    path = ROOT / "config" / "note-content-guard.yaml"
    if not path.is_file():
        return []
    try:
        import yaml  # type: ignore[import-untyped]

        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception:
        return []
    rules = data.get("section_snippets") or []
    return [r for r in rules if isinstance(r, dict)]


def _section_for_heading(text: str, heading_contains: str) -> tuple[str, int, int] | None:
    pattern = re.compile(
        rf"(?ms)^(## [^\n]*{re.escape(heading_contains)}[^\n]*\n)(.*?)(?=^## |\Z)"
    )
    m = pattern.search(text)
    if not m:
        return None
    return m.group(2), m.start(2), m.end(2)


def _remap_sids(sentence: str, sid_to_reader: dict[str, str]) -> str:
    def repl(m: re.Match[str]) -> str:
        sid = f"S{m.group(1)}"
        return f"[{sid_to_reader.get(sid, m.group(1))}]"

    return SID_TAG.sub(repl, sentence)


def _sentence_from_readable(
    readable: str, phrase: str, heading_hint: str, sid_to_reader: dict[str, str]
) -> str | None:
    sec = _section_for_heading(readable, heading_hint)
    if not sec:
        return None
    body, _, _ = sec
    for line in body.splitlines():
        line = line.strip()
        if phrase in line and line.startswith("-"):
            sent = re.sub(r"^-\s*", "", line).strip()
            return _remap_sids(sent, sid_to_reader)
    for para in re.split(r"\n\n+", body):
        if phrase in para:
            sent = " ".join(para.replace("\n", " ").split())
            return _remap_sids(sent, sid_to_reader)
    return None


def patch_required_snippets(
    draft: str, date: str, sid_to_reader: dict[str, str]
) -> tuple[str, dict]:
    """必須フレーズが節から消えていたら readable から1文だけ差し戻す。"""
    meta: dict = {"restored": []}
    readable_path = ROOT / f"drafts/{date}-readable.md"
    if not readable_path.is_file():
        return draft, meta
    readable = readable_path.read_text(encoding="utf-8", errors="replace")

    for rule in _guard_config():
        heading = str(rule.get("section_heading_contains") or "")
        phrases = [str(p) for p in (rule.get("must_phrases") or []) if p]
        if not heading or not phrases:
            continue
        loc = _section_for_heading(draft, heading)
        if not loc:
            continue
        sec_body, start, end = loc
        if all(p in sec_body for p in phrases):
            continue
        sent: str | None = None
        hit_phrase = ""
        for phrase in phrases:
            if phrase in sec_body:
                continue
            cand = _sentence_from_readable(readable, phrase, heading, sid_to_reader)
            if cand and cand not in sec_body:
                sent = cand
                hit_phrase = phrase
                break
        if not sent or sent in draft:
            continue
        # 節の先頭段落末尾へ1文だけ差し込み（節末に孤立させない）
        paras = [p for p in re.split(r"\n\n+", sec_body) if p.strip()]
        if not paras:
            continue
        first = paras[0].rstrip()
        merged_first = f"{first} {sent}"
        new_sec_body = sec_body.replace(first, merged_first, 1)
        draft = draft[:start] + new_sec_body + draft[end:]
        meta["restored"].append(f"{heading}:{hit_phrase}")
    return draft, meta


def section_regression_warnings(draft: str, previous: str) -> list[str]:
    """節ごとに大幅な文字数減（tables/必須語）があれば警告。"""
    warnings: list[str] = []
    if not previous.strip():
        return warnings

    def sections(t: str) -> dict[str, str]:
        out: dict[str, str] = {}
        parts = re.split(r"(?m)^## ", t)
        for part in parts[1:]:
            name = part.split("\n", 1)[0].strip()
            out[name] = part
        return out

    old_s = sections(previous)
    new_s = sections(draft)
    for name, old_body in old_s.items():
        if name not in new_s:
            warnings.append(f"SEC-MISSING: ## {name}")
            continue
        new_body = new_s[name]
        if len(new_body) < len(old_body) * 0.82 and "|" in old_body and "|" not in new_body:
            warnings.append(f"SEC-SHRINK-TABLE: ## {name}")
        if old_body.count("|") >= 4 and new_body.count("|") < old_body.count("|") - 2:
            warnings.append(f"SEC-ROW-LOSS: ## {name}")
    return warnings


def snapshot_path(date: str) -> Path:
    d = ROOT / ".prototype" / "note-draft-snapshots"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{date}-note-free-draft.md"


def save_snapshot(date: str, text: str) -> None:
    snapshot_path(date).write_text(text, encoding="utf-8")


def load_snapshot(date: str) -> str | None:
    p = snapshot_path(date)
    return p.read_text(encoding="utf-8") if p.is_file() else None