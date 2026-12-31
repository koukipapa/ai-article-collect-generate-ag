#!/usr/bin/env python3
"""Draft note-sales-quality.md from structural SQ checks (⑯′ scaffold)."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def _competitor_urls_filled(brief: str) -> int:
    n = 0
    for line in brief.splitlines():
        if line.startswith("|") and "http" in line.lower():
            if "プラットフォーム" in line or "---" in line:
                continue
            n += 1
    return n


def check_sq(date: str) -> list[dict]:
    draft = ROOT / "drafts" / f"{date}-note-free-draft.md"
    series = ROOT / "drafts" / f"{date}-note-series.md"
    plan = ROOT / "drafts" / f"{date}-note-plan.json"
    paid = ROOT / "drafts" / f"{date}-note-paid-outline.md"
    competitor = ROOT / "drafts" / f"{date}-note-competitor-brief.md"
    text = _read(draft)
    rows: list[dict] = []

    ok01 = not re.search(r"^\s*-\s+\*\*フック:\*\*", text, re.M) and not re.search(
        r"^\s*-\s+\*\*約束:\*\*", text, re.M
    )
    rows.append({"id": "SQ-01", "label": "制作メモ残り", "pass": ok01, "memo": "フック/約束ラベルなし" if ok01 else "制作ラベルが残っている"})

    lead = "## はじめに" in text and len(text.split("## はじめに", 1)[-1].split("\n##", 1)[0]) > 80
    rows.append({"id": "SQ-02", "label": "リード（はじめに）", "pass": lead, "memo": "段落あり" if lead else "はじめにが短い/なし"})

    ok03 = bool(re.search(r"シリーズ第|第2回|次回", text))
    rows.append({"id": "SQ-03", "label": "回遊・CTA", "pass": ok03, "memo": "シリーズ/次回の導線あり" if ok03 else "導線が弱い"})

    paid_ok = paid.is_file() and bool(re.search(r"第5回|有料", text))
    rows.append(
        {
            "id": "SQ-04",
            "label": "有料アウトライン整合",
            "pass": paid_ok,
            "memo": "paid-outline あり＋本文言及" if paid_ok else "outline 未生成または本文に有料導線なし",
        }
    )

    diff_report = ROOT / "drafts" / f"{date}-note-differentiation-report.md"
    comp_text = _read(series) + _read(plan) + _read(competitor)
    urls_filled = _competitor_urls_filled(_read(competitor)) if competitor.is_file() else 0

    ok05 = (
        diff_report.is_file()
        or competitor.is_file()
        or bool(re.search(r"競合|差分|独自|Zenn|Qiita|note\.com", comp_text, re.I))
    )
    memo = "differentiation-report あり" if diff_report.is_file() else "series/plan/competitor-brief"
    if urls_filled < 2 and diff_report.is_file():
        memo += f"（競合 URL {urls_filled}件・Agent で2件推奨）"
    rows.append(
        {
            "id": "SQ-05",
            "label": "競合・差分メモ",
            "pass": ok05,
            "memo": memo if ok05 else "⑬b 独自価値パックまたは競合ブリーフを生成",
        }
    )

    return rows


def render(date: str, rows: list[dict], agent_note: str = "") -> str:
    fails = [r for r in rows if not r["pass"]]
    verdict = "PASS" if not fails else "FAIL"
    lines = [
        f"# note 販売品質 — {date}（⑯′・参考）",
        "",
        "対象: `drafts/{date}-note-free-draft.md`".replace("{date}", date),
        "実施: `note_sales_scaffold.py` + `note-sales-quality-reviewer`（任意追記）",
        "",
        f"## Verdict: **{verdict}**",
        "",
        "> **参考ゲート** — ⑮⑯の投稿ゲートを置き換えません。ファクトの正本は readable + ⑯。",
        "",
        "| # | 項目 | 結果 | メモ |",
        "|---|------|------|------|",
    ]
    for r in rows:
        res = "PASS" if r["pass"] else "FAIL"
        lines.append(f"| {r['id']} | {r['label']} | **{res}** | {r['memo']} |")
    lines.extend(["", "## Findings", ""])
    if fails:
        for r in fails:
            lines.append(f"- **{r['id']}** — {r['memo']}")
    else:
        lines.append("（none open）")
    if agent_note:
        lines.extend(["", "## レビュアー追記", "", agent_note])
    lines.extend(
        [
            "",
            "## 注記",
            "",
            "- FAIL でも運用既定では **投稿を自動ブロックしない**（UI は参考バッジのみ）。",
            "- SQ-05 は将来 `note-publish-planner` の競合調査で強化。",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    rows = check_sq(args.date)
    body = render(args.date, rows)
    if args.write:
        out = ROOT / "drafts" / f"{args.date}-note-sales-quality.md"
        out.write_text(body, encoding="utf-8")
        print(f"Wrote {out.relative_to(ROOT)}")
    else:
        print(body)
    if args.write:
        raise SystemExit(0)
    fails = sum(1 for r in rows if not r["pass"])
    raise SystemExit(0 if fails == 0 else 1)


if __name__ == "__main__":
    main()