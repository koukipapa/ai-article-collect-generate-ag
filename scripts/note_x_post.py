#!/usr/bin/env python3
"""note 無料稿から X（Twitter）投稿文を生成。プロフィールへ誘導。"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROFILE = "https://note.com/echo_tonari2026"
MAX_CHARS = 275


def promo_config() -> dict:
    path = ROOT / "config" / "note-promo.yaml"
    if not path.is_file():
        return {"note_profile_url": DEFAULT_PROFILE, "x_hashtags": []}
    try:
        import yaml  # type: ignore[import-untyped]

        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception:
        data = {}
    if not isinstance(data, dict):
        data = {}
    data.setdefault("note_profile_url", DEFAULT_PROFILE)
    data.setdefault("x_hashtags", [])
    return data


def x_post_path(date_str: str) -> Path:
    return ROOT / "drafts" / f"{date_str}-x-post.txt"


def resolve_link(_date_str: str, promo: dict) -> tuple[str, str]:
    """X 投稿の CTA はプロフィールへ（記事単体 URL は使わない）。"""
    profile = (promo.get("note_profile_url") or DEFAULT_PROFILE).strip()
    return profile, "profile"


def extract_headline(draft: str) -> tuple[str, str]:
    title = ""
    subtitle = ""
    for line in draft.splitlines():
        s = line.strip()
        if not s or s == "---":
            continue
        if s.startswith("# ") and not title:
            title = s[2:].strip()
            continue
        if title and not subtitle:
            subtitle = re.sub(r"\*\*", "", s).strip()
            if "｜" in subtitle:
                subtitle = subtitle.split("｜", 1)[-1].strip()
            break
    short = re.sub(r"^【[^】]+】\s*", "", title).strip() or title
    return short, subtitle


def build_tweet(short_title: str, subtitle: str, link: str, hashtags: list[str]) -> str:
    cta = "続きは note で 👇"
    lines = [short_title.rstrip("。")]
    if subtitle and subtitle != short_title:
        sub = subtitle.rstrip("。")
        if len(sub) > 72:
            sub = sub[:71] + "…"
        lines.append(sub)
    lines.extend(["", cta, link])
    text = "\n".join(lines)
    tags = [t if t.startswith("#") else f"#{t}" for t in hashtags if t]
    if tags:
        tag_line = " ".join(tags)
        candidate = text + "\n\n" + tag_line
        if len(candidate) <= MAX_CHARS:
            text = candidate
    while len(text) > MAX_CHARS and len(lines[0]) > 24:
        lines[0] = lines[0][:-1].rstrip() + "…"
        text = "\n".join(lines + ["", cta, link])
    return text[:MAX_CHARS]


def x_intent_url(text: str) -> str:
    return f"https://x.com/intent/tweet?text={quote(text)}"


def generate(date_str: str, *, write_file: bool = True) -> dict:
    draft_path = ROOT / "drafts" / f"{date_str}-note-free-draft.md"
    if not draft_path.is_file():
        return {"ok": False, "error": "note-free-draft がありません", "date": date_str}
    promo = promo_config()
    draft = draft_path.read_text(encoding="utf-8", errors="replace")
    short, subtitle = extract_headline(draft)
    link, link_kind = resolve_link(date_str, promo)
    hashtags = [str(h) for h in (promo.get("x_hashtags") or []) if h]
    content = build_tweet(short, subtitle, link, hashtags)
    out = {
        "ok": True,
        "date": date_str,
        "content": content,
        "chars": len(content),
        "within_limit": len(content) <= MAX_CHARS,
        "profile_url": promo.get("note_profile_url", DEFAULT_PROFILE),
        "link_url": link,
        "link_kind": link_kind,
        "intent_url": x_intent_url(content),
        "path": str(x_post_path(date_str).relative_to(ROOT)),
    }
    if write_file:
        x_post_path(date_str).write_text(content + "\n", encoding="utf-8")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate X post text from note-free-draft")
    ap.add_argument("--date", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    result = generate(args.date, write_file=not args.dry_run)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif result.get("ok"):
        print(result["content"])
        print(f"--- ({result['chars']} chars) → {result['path']}", file=sys.stderr)
    else:
        print(result.get("error", "failed"), file=sys.stderr)
    return 0 if result.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())