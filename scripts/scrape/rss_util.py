from __future__ import annotations

import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any
from urllib.parse import urlparse

_last_fetch = 0.0


def fetch_url(url: str, user_agent: str, timeout: int = 30, delay: float = 0.0) -> bytes:
    global _last_fetch
    if delay > 0:
        elapsed = time.time() - _last_fetch
        if elapsed < delay:
            time.sleep(delay - elapsed)
    req = urllib.request.Request(url, headers={"User-Agent": user_agent})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    _last_fetch = time.time()
    return data


def strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text or "").strip()


def parse_rss_or_atom(xml_bytes: bytes) -> list[dict[str, str]]:
    root = ET.fromstring(xml_bytes)
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    items: list[dict[str, str]] = []

    for item in root.findall(".//item"):
        title = item.findtext("title") or ""
        link = item.findtext("link") or ""
        desc = item.findtext("description") or item.findtext("summary") or ""
        pub = item.findtext("pubDate") or item.findtext("date") or ""
        if link:
            items.append(
                {
                    "title": strip_html(title),
                    "url": link.strip(),
                    "snippet": strip_html(desc)[:500],
                    "published": pub,
                }
            )

    for entry in root.findall(".//atom:entry", ns):
        title = entry.findtext("atom:title", default="", namespaces=ns) or ""
        link_el = entry.find("atom:link[@rel='alternate']", ns) or entry.find("atom:link", ns)
        link = (link_el.get("href") if link_el is not None else "") or ""
        summary = entry.findtext("atom:summary", default="", namespaces=ns) or ""
        updated = entry.findtext("atom:updated", default="", namespaces=ns) or ""
        if link:
            items.append(
                {
                    "title": strip_html(title),
                    "url": link.strip(),
                    "snippet": strip_html(summary)[:500],
                    "published": updated,
                }
            )

    if not items:
        for entry in root.findall(".//{http://www.w3.org/2005/Atom}entry"):
            title = entry.findtext("{http://www.w3.org/2005/Atom}title") or ""
            link_el = entry.find("{http://www.w3.org/2005/Atom}link")
            link = link_el.get("href") if link_el is not None else ""
            if link:
                items.append({"title": strip_html(title), "url": link, "snippet": "", "published": ""})
    return items


def normalize_entry(
    post: dict[str, str],
    *,
    channel: str,
    feed_id: str,
    lang: str,
    tier: str,
    fetched_at: str,
) -> dict[str, Any] | None:
    url = (post.get("url") or "").strip()
    if not url:
        return None
    return {
        "url": url,
        "title": post.get("title") or "",
        "snippet": post.get("snippet") or "",
        "lang": lang,
        "tier": tier,
        "channel": channel,
        "feed_id": feed_id,
        "published": post.get("published") or "",
        "fetched_at": fetched_at,
        "host": urlparse(url).netloc.lower().removeprefix("www."),
    }