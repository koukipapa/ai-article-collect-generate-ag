"""Fetch article-like links from configured listing pages (robots.txt respected)."""

from __future__ import annotations

import re
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

from scrape.rss_util import fetch_url

_SKIP_EXT = re.compile(r"\.(css|js|png|jpe?g|gif|webp|ico|svg|woff2?|pdf|zip)(\?|$)", re.I)


class _LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        href = None
        title = ""
        for k, v in attrs:
            if k == "href" and v:
                href = v.strip()
            if k == "title" and v:
                title = v.strip()
        if href:
            self.links.append((href, title))


def _robots_allows(url: str, user_agent: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp = RobotFileParser()
    try:
        rp.set_url(robots_url)
        rp.read()
        return rp.can_fetch(user_agent, url)
    except Exception:
        # Unknown robots — skip HTML scrape (fail closed)
        return False


def _link_ok(
    abs_url: str,
    *,
    listing_host: str,
    same_host: bool,
    path_contains: list[str],
    path_regex: str | None,
) -> bool:
    parsed = urlparse(abs_url)
    if parsed.scheme not in ("http", "https"):
        return False
    host = parsed.netloc.lower().removeprefix("www.")
    if same_host and host != listing_host:
        return False
    path = parsed.path or "/"
    if _SKIP_EXT.search(path):
        return False
    if path_contains and not any(p in path for p in path_contains):
        return False
    if path_regex and not re.search(path_regex, abs_url):
        return False
    # Drop nav / fragment-only
    if path in ("/", "") and not parsed.query:
        return False
    return True


def collect_html_listing(
    listing: dict[str, Any],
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
    """One configured listing page → normalized source rows."""
    from scrape.rss_util import normalize_entry

    listing_url = (listing.get("listing_url") or "").strip()
    if not listing_url:
        return [], []

    feed_id = listing.get("id") or listing_url
    lang = listing.get("lang") or lang_default
    tier = listing.get("tier") or tier_default
    errors: list[dict[str, Any]] = []

    if not _robots_allows(listing_url, user_agent):
        errors.append(
            {
                "channel": channel,
                "feed_id": feed_id,
                "listing_url": listing_url,
                "error": "robots.txt disallows listing fetch",
            }
        )
        return [], errors

    try:
        html_bytes = fetch_url(listing_url, user_agent, delay=delay)
        html = html_bytes.decode("utf-8", errors="replace")
    except Exception as exc:  # noqa: BLE001
        errors.append(
            {"channel": channel, "feed_id": feed_id, "listing_url": listing_url, "error": str(exc)}
        )
        return [], errors

    parser = _LinkParser()
    parser.feed(html)
    listing_host = urlparse(listing_url).netloc.lower().removeprefix("www.")
    same_host = bool(listing.get("same_host", True))
    path_contains = list(listing.get("path_contains") or [])
    path_regex = listing.get("path_regex")

    ok: list[dict[str, Any]] = []
    for href, anchor_title in parser.links:
        abs_url = urljoin(listing_url, href)
        abs_url = abs_url.split("#")[0]
        if not _link_ok(
            abs_url,
            listing_host=listing_host,
            same_host=same_host,
            path_contains=path_contains,
            path_regex=path_regex,
        ):
            continue
        if abs_url in seen_urls:
            continue
        seen_urls.add(abs_url)
        row = normalize_entry(
            {"title": anchor_title or abs_url, "url": abs_url, "snippet": "", "published": ""},
            channel=channel,
            feed_id=feed_id,
            lang=lang,
            tier=tier,
            fetched_at=fetched_at,
        )
        if row:
            row["collect_method"] = "html_listing"
            ok.append(row)
        if len(ok) >= max_items:
            break
    return ok, errors