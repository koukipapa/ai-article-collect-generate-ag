#!/usr/bin/env python3
"""Compute derived note metrics from drafts/DATE-note-metrics-input.yaml."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

try:
    import yaml
except ImportError:
    yaml = None


def safe_div(num: float, den: float) -> str:
    if not den:
        return "—"
    return f"{100.0 * num / den:.2f}%"


def run(date: str) -> int:
    path = ROOT / "drafts" / f"{date}-note-metrics-input.yaml"
    if not path.is_file():
        print(f"Missing {path}")
        return 1
    if yaml is None:
        print("pip install PyYAML")
        return 1
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}

    for label in ("period_7d", "period_30d"):
        p = data.get(label) or {}
        pv = float(p.get("pv") or 0)
        skills = float(p.get("skills") or 0)
        comments = float(p.get("comments") or 0)
        purchases = float(p.get("purchases") or 0)
        follow = float(p.get("follow_delta") or 0)
        price = float(p.get("price_yen") or 0)
        revenue = purchases * price
        print(f"\n=== {label} ===")
        print(f"スキ率: {safe_div(skills, pv)}")
        print(f"コメント率: {safe_div(comments, pv)}")
        print(f"フォロー転換率: {safe_div(follow, pv)}")
        print(f"購入転換率: {safe_div(purchases, pv)}")
        print(f"売上: {int(revenue)} 円" if price else f"売上: — (price_yen 未設定)")
    return 0


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    sys.exit(run(args.date))


if __name__ == "__main__":
    main()