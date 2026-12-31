#!/usr/bin/env python3
"""Generate FC evidence rows (Sx + trusted metadata) for note pre-publish checklist."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Key numeric anchors checked in ⑯ (display only; human/agent fills excerpt)
NUMERIC_CHECKS = [
    ("FC-03", "S1", "hard 正答率 約20pt 上昇（クエリライブラリ無効比）"),
    ("FC-05a", "S7", "330 試行（66×5）"),
    ("FC-05b", "S7", "Fusion 71.2%、471 Wh/試行"),
    ("FC-05c", "S7", "次点 65.8%、800 Wh（2026-11-19 スナップショット）"),
    ("FC-05d", "S7", "約41% 点推定、36–46% Monte Carlo レンジ"),
]


def load_trusted(date: str) -> list[dict]:
    p = ROOT / "data" / "raw" / date / "sources-trusted.json"
    if not p.is_file():
        return []
    data = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return [x for x in data if isinstance(x, dict)]
    if isinstance(data, dict):
        for key in ("primary", "sources"):
            if key in data and isinstance(data[key], list):
                return [x for x in data[key] if isinstance(x, dict)]
    return []


def source_by_id(sources: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for s in sources:
        sid = s.get("id") or s.get("source_id")
        if sid:
            out[str(sid)] = s
    return out


def run(date: str) -> str:
    sources = load_trusted(date)
    by_id = source_by_id(sources)
    audit_path = ROOT / "audits" / f"{date}-report.md"
    audit_pass = audit_path.is_file() and "Verdict: PASS" in audit_path.read_text(encoding="utf-8", errors="replace")

    lines = [
        "## 根拠行（再現用・⑯ 付録）",
        "",
        "自動生成。エージェントは各 **原文抜粋** を収集 JSON / 英語骨子から埋めること。",
        "",
        f"- ⑩ 監査: `audits/{date}-report.md` → **{'PASS' if audit_pass else '未到達/要確認'}**",
        f"- 正本: `drafts/{date}-readable.md`",
        f"- note 稿: `drafts/{date}-note-free-draft.md`",
        "",
        "### [Sx] 一次 URL（trusted JSON）",
        "",
        "| id | title（短） | published | url | 確認者メモ |",
        "|----|-------------|-----------|-----|------------|",
    ]
    for sid in sorted(by_id.keys(), key=lambda x: (len(x), x)):
        s = by_id[sid]
        title = (s.get("title") or "")[:48].replace("|", "/")
        pub = s.get("published") or s.get("pubDate") or "—"
        url = s.get("url") or ""
        lines.append(f"| {sid} | {title} | {pub} | {url} | （抜粋・段落は人手/⑩参照） |")

    lines.extend(["", "### 数値アンカー（⑯ 照合リスト）", "", "| check_id | [Sx] | 主張（要約） | 原文抜粋 / JSON フィールド |", "|----------|------|--------------|-------------------------|"])
    for cid, sid, claim in NUMERIC_CHECKS:
        lines.append(f"| {cid} | {sid} | {claim} | （未記入 → エージェントが埋める） |")

    lines.extend(
        [
            "",
            "### PASS の意味（明示）",
            "",
            "- **⑯ PASS** = note 稿が **readable（技術正本）** と数値・URL・ラベルで整合していること。",
            "- **≠** 公式 HTML を人手で全文再読したことの証明。",
            "- **≠** URL の HTTP 生存（→ `note_url_lint.py` / ⑯b）。",
            "- 一次整合の上位ゲートは **⑩ auditor** + `sources-trusted.json`。",
            "",
        ]
    )

    out = ROOT / "drafts" / f"{date}-note-fc-evidence.md"
    body = "\n".join(lines)
    out.write_text(body, encoding="utf-8")
    return body


def append_to_checklist(date: str) -> None:
    checklist = ROOT / "drafts" / f"{date}-note-pre-publish-checklist.md"
    evidence = ROOT / "drafts" / f"{date}-note-fc-evidence.md"
    if not checklist.is_file() or not evidence.is_file():
        return
    text = checklist.read_text(encoding="utf-8")
    marker = "## 根拠行（再現用・⑯ 付録）"
    if marker in text:
        return
    ev = evidence.read_text(encoding="utf-8")
    checklist.write_text(text.rstrip() + "\n\n---\n\n" + ev, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--append-checklist", action="store_true")
    args = ap.parse_args()
    run(args.date)
    if args.append_checklist:
        append_to_checklist(args.date)
    print(f"Wrote drafts/{args.date}-note-fc-evidence.md")


if __name__ == "__main__":
    main()