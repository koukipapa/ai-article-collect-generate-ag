#!/usr/bin/env python3
"""Fetch RSS feeds from config/trusted-sources.yaml → data/raw/YYYY-MM-DD/sources.json"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "trusted-sources.yaml"
RAW_DIR = ROOT / "data" / "raw"

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore

USER_AGENT = "ai-article-collect-generate-ag/1.0 (RSS collector prototype)"


def load_config() -> dict[str, Any]:
    if yaml is None:
        raise SystemExit("PyYAML required: pip install -r requirements.txt")
    with CONFIG_PATH.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def fetch_url(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text or "").strip()


def parse_rss(xml_bytes: bytes) -> list[dict[str, str]]:
    root = ET.fromstring(xml_bytes)
    items: list[dict[str, str]] = []
    for item in root.findall(".//item"):
        title = item.findtext("title") or ""
        link = item.findtext("link") or ""
        desc = item.findtext("description") or item.findtext("{http://purl.org/rss/1.0/modules/content/}encoded") or ""
        pub = item.findtext("pubDate") or ""
        if link:
            items.append(
                {
                    "title": strip_html(title),
                    "url": link.strip(),
                    "snippet": strip_html(desc)[:500],
                    "published": pub.strip(),
                }
            )
    # Atom
    if not items:
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        for entry in root.findall(".//atom:entry", ns):
            title = entry.findtext("atom:title", default="", namespaces=ns)
            link_el = entry.find("atom:link[@rel='alternate']", ns) or entry.find("atom:link", ns)
            link = link_el.get("href", "") if link_el is not None else ""
            summary = entry.findtext("atom:summary", default="", namespaces=ns)
            updated = entry.findtext("atom:updated", default="", namespaces=ns)
            if link:
                items.append(
                    {
                        "title": strip_html(title),
                        "url": link.strip(),
                        "snippet": strip_html(summary)[:500],
                        "published": updated.strip(),
                    }
                )
    return items


def host_allowed(host: str, tiers: dict[str, Any]) -> str | None:
    host = host.lower().removeprefix("www.")
    for name in ("primary", "secondary"):
        block = tiers.get(name) or {}
        for domain in block.get("domains") or []:
            d = domain.lower()
            if host == d or host.endswith("." + d):
                return name
    return None


def collect_for_date(date_str: str, max_per_feed: int = 8) -> dict[str, Any]:
    cfg = load_config()
    feeds = cfg.get("rss_and_endpoints") or []
    tiers = cfg.get("tiers") or {}
    fetched_at = datetime.now(timezone.utc).isoformat()
    entries: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    seq = 0

    for feed in feeds:
        url = feed.get("url")
        if not url:
            continue
        tier = feed.get("tier") or "primary"
        lang = feed.get("lang") or "en"
        feed_id = feed.get("id") or urlparse(url).netloc
        try:
            xml_bytes = fetch_url(url)
            posts = parse_rss(xml_bytes)[:max_per_feed]
        except Exception as exc:  # noqa: BLE001 — collector logs and continues
            entries.append(
                {
                    "id": None,
                    "feed_id": feed_id,
                    "error": str(exc),
                    "feed_url": url,
                }
            )
            continue

        for post in posts:
            parsed = urlparse(post["url"])
            host = parsed.netloc.lower().removeprefix("www.")
            resolved_tier = host_allowed(host, tiers) or tier
            if resolved_tier == "excluded":
                continue
            if post["url"] in seen_urls:
                continue
            seen_urls.add(post["url"])
            seq += 1
            entries.append(
                {
                    "id": f"S{seq}",
                    "url": post["url"],
                    "title": post["title"],
                    "snippet": post["snippet"],
                    "lang": lang,
                    "tier": resolved_tier,
                    "feed_id": feed_id,
                    "published": post.get("published") or "",
                    "fetched_at": fetched_at,
                }
            )

    primary = [e for e in entries if e.get("id") and e.get("tier") == "primary"]
    payload = {
        "date": date_str,
        "collector": "scripts/collect.py",
        "fetched_at": fetched_at,
        "config_version": cfg.get("version"),
        "items": primary,
        "secondary_and_errors": [e for e in entries if not e.get("id") or e.get("tier") != "primary"],
    }
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect trusted RSS into sources.json")
    parser.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"), help="YYYY-MM-DD (folder name)")
    parser.add_argument("--max-per-feed", type=int, default=8)
    args = parser.parse_args()

    out_dir = RAW_DIR / args.date
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "sources.json"

    payload = collect_for_date(args.date, max_per_feed=args.max_per_feed)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    n = len(payload["items"])
    print(f"Wrote {out_path} ({n} primary items)")
    if n == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()