#!/usr/bin/env python3
"""Step 2: sources.json → sources-trusted.json + trust-log.md"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "trusted-sources.yaml"

try:
    import yaml
except ImportError:
    yaml = None


def load_yaml() -> dict:
    if yaml is None:
        raise SystemExit("PyYAML required: pip install -r requirements.txt")
    with CONFIG_PATH.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def tier_for_host(host: str, tiers: dict) -> str | None:
    host = host.lower().removeprefix("www.")
    for name in ("primary", "secondary"):
        for domain in (tiers.get(name) or {}).get("domains") or []:
            d = domain.lower()
            if host == d or host.endswith("." + d):
                return name
    return None


def classify_item(item: dict, tiers: dict) -> tuple[str, str]:
    url = item.get("url") or ""
    parsed = urlparse(url)
    host = parsed.netloc.lower().removeprefix("www.")
    if not host:
        return "excluded", "missing url"
    from_yaml = tier_for_host(host, tiers)
    from_item = item.get("tier")
    if from_yaml == "primary" or (from_item == "primary" and from_yaml != "secondary"):
        if from_yaml == "primary":
            return "primary", f"domain {host} in allowlist (primary)"
        return "primary", f"collector tier primary; domain {host}"
    if from_yaml == "secondary" or from_item == "secondary":
        return "context_only", f"secondary tier ({host})"
    return "excluded", f"domain {host} not in trusted-sources.yaml"


def run(date_str: str) -> int:
    raw_dir = ROOT / "data" / "raw" / date_str
    src_path = raw_dir / "sources.json"
    if not src_path.is_file():
        print(f"Missing {src_path}")
        return 1

    cfg = load_yaml()
    tiers = cfg.get("tiers") or {}
    src = json.loads(src_path.read_text(encoding="utf-8"))

    primary: list[dict] = []
    context_only: list[dict] = []
    excluded: list[dict] = []
    log_lines: list[str] = [f"# trust-log {date_str}", ""]

    all_entries = list(src.get("items") or [])
    for extra in src.get("secondary_and_errors") or []:
        if extra.get("id") or extra.get("url"):
            all_entries.append(extra)
    for extra in src.get("context_and_competitor") or []:
        if extra.get("id") or extra.get("url"):
            all_entries.append(extra)

    for item in all_entries:
        if item.get("error"):
            log_lines.append(f"- SKIP feed error: {item.get('feed_id')} — {item.get('error')}")
            continue
        kind, reason = classify_item(item, tiers)
        entry = {k: v for k, v in item.items() if k != "error"}
        if kind == "primary":
            primary.append(entry)
            log_lines.append(f"- KEEP primary [{entry.get('id')}]: {reason}")
        elif kind == "context_only":
            entry["context_only"] = True
            context_only.append(entry)
            log_lines.append(f"- KEEP context-only [{entry.get('id')}]: {reason}")
        else:
            excluded.append(entry)
            log_lines.append(f"- DROP [{entry.get('id', '?')}]: {reason}")

    out = {
        "date": date_str,
        "rated_at": datetime.now(timezone.utc).isoformat(),
        "primary": primary,
        "context_only": context_only,
        "excluded_count": len(excluded),
    }
    out_path = raw_dir / "sources-trusted.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    (raw_dir / "trust-log.md").write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    print(f"Wrote {out_path} ({len(primary)} primary, {len(context_only)} context-only)")
    if not primary:
        print("WARNING: zero primary sources — do not proceed to writer")
        return 1
    return 0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)
    args = parser.parse_args()
    sys.exit(run(args.date))


if __name__ == "__main__":
    main()