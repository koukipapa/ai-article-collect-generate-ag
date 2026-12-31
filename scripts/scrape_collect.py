#!/usr/bin/env python3
"""Full-channel scrape/feeds → data/raw/YYYY-MM-DD/sources.json (applied mass-production mode)."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
CONFIG_PATH = ROOT / "config" / "scrape-targets.yaml"
RAW_DIR = ROOT / "data" / "raw"

try:
    import yaml
except ImportError:
    yaml = None

from scrape.html_listing import collect_html_listing  # noqa: E402
from scrape.rss_util import fetch_url, normalize_entry, parse_rss_or_atom  # noqa: E402


def load_config() -> dict[str, Any]:
    if yaml is None:
        raise SystemExit("PyYAML required: pip install -r requirements.txt")
    with CONFIG_PATH.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def collect_feed_list(
    feeds: list[dict[str, Any]],
    *,
    channel: str,
    lang_default: str,
    tier_default: str,
    user_agent: str,
    delay: float,
    max_items: int,
    fetched_at: str,
    seen_urls: set[str],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    ok: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    for feed in feeds:
        url = feed.get("url")
        if not url:
            continue
        feed_id = feed.get("id") or url
        lang = feed.get("lang") or lang_default
        tier = feed.get("tier") or tier_default
        try:
            xml_bytes = fetch_url(url, user_agent, delay=delay)
            posts = parse_rss_or_atom(xml_bytes)[:max_items]
        except Exception as exc:  # noqa: BLE001
            errors.append({"channel": channel, "feed_id": feed_id, "feed_url": url, "error": str(exc)})
            continue
        for post in posts:
            row = normalize_entry(
                post,
                channel=channel,
                feed_id=feed_id,
                lang=lang,
                tier=tier,
                fetched_at=fetched_at,
            )
            if not row or row["url"] in seen_urls:
                continue
            seen_urls.add(row["url"])
            ok.append(row)
    return ok, errors


def assign_ids(items: list[dict[str, Any]]) -> None:
    for i, item in enumerate(items, start=1):
        item["id"] = f"S{i}"


def collect_for_date(date_str: str, max_per_channel: int | None = None) -> dict[str, Any]:
    cfg = load_config()
    rl = cfg.get("rate_limit") or {}
    user_agent = rl.get("user_agent") or "ai-article-collect-generate-ag/2.0"
    delay = float(rl.get("delay_seconds_between_requests") or 1.0)
    max_items = max_per_channel or int(rl.get("max_items_per_channel") or 12)
    fetched_at = datetime.now(timezone.utc).isoformat()
    channels = cfg.get("channels") or {}
    seen: set[str] = set()
    all_items: list[dict[str, Any]] = []
    all_errors: list[dict[str, Any]] = []

    for ch_name, ch_cfg in channels.items():
        if not isinstance(ch_cfg, dict):
            continue
        lang_d = ch_cfg.get("lang_default") or "en"
        tier_d = ch_cfg.get("tier_default") or "secondary"
        for key in ("rss", "atom"):
            feeds = ch_cfg.get(key) or []
            if not feeds:
                continue
            ok, err = collect_feed_list(
                feeds,
                channel=ch_name,
                lang_default=lang_d,
                tier_default=tier_d,
                user_agent=user_agent,
                delay=delay,
                max_items=max_items,
                fetched_at=fetched_at,
                seen_urls=seen,
            )
            all_items.extend(ok)
            all_errors.extend(err)
        for listing in ch_cfg.get("html_listings") or []:
            ok, err = collect_html_listing(
                listing,
                channel=ch_name,
                lang_default=lang_d,
                tier_default=tier_d,
                user_agent=user_agent,
                delay=delay,
                max_items=max_items,
                fetched_at=fetched_at,
                seen_urls=seen,
            )
            all_items.extend(ok)
            all_errors.extend(err)

    for prof in cfg.get("note_profiles") or []:
        rss = prof.get("rss")
        if not rss:
            continue
        feed = [{"id": prof.get("id") or "note-profile", "url": rss}]
        ok, err = collect_feed_list(
            feed,
            channel="note",
            lang_default="ja",
            tier_default="secondary",
            user_agent=user_agent,
            delay=delay,
            max_items=max_items,
            fetched_at=fetched_at,
            seen_urls=seen,
        )
        all_items.extend(ok)
        all_errors.extend(err)

    primary = [e for e in all_items if e.get("tier") == "primary"]
    secondary = [e for e in all_items if e.get("tier") != "primary"]
    assign_ids(primary)
    seq = len(primary)
    for e in secondary:
        seq += 1
        e["id"] = f"C{seq}"

    return {
        "date": date_str,
        "product_mode": cfg.get("product_mode"),
        "collector": "scripts/scrape_collect.py",
        "fetched_at": fetched_at,
        "config_version": cfg.get("version"),
        "channel_counts": {
            ch: sum(1 for x in all_items if x.get("channel") == ch)
            for ch in sorted({x.get("channel") for x in all_items if x.get("channel")})
        },
        "items": primary,
        "context_and_competitor": secondary,
        "errors": all_errors,
        "applied_production": cfg.get("applied_production"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape all channels into sources.json")
    parser.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"))
    parser.add_argument("--max-per-channel", type=int, default=None)
    args = parser.parse_args()

    out_dir = RAW_DIR / args.date
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = collect_for_date(args.date, max_per_channel=args.max_per_channel)
    out_path = out_dir / "sources.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    meta_path = out_dir / "scrape-meta.json"
    meta_path.write_text(
        json.dumps(
            {
                "channel_counts": payload.get("channel_counts"),
                "errors": payload.get("errors"),
                "applied_production": payload.get("applied_production"),
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    n = len(payload["items"]) + len(payload.get("context_and_competitor") or [])
    print(f"Wrote {out_path} (primary={len(payload['items'])}, all={n})")
    print("channels:", payload.get("channel_counts"))
    if not payload["items"] and n == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()