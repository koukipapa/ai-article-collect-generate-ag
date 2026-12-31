#!/usr/bin/env python3
"""⑯向け: note 稿の危険な一括ラベル（例: いずれも推定）を検出。"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RULES: list[tuple[str, re.Pattern[str], str]] = [
    (
        "FP-S7-01",
        re.compile(r"主要結果（いずれも推定）"),
        "成功数・成功率は試行結果、Wh は推定と分けて表記する",
    ),
    (
        "FP-S7-02",
        re.compile(r"\[S7\].*数値はすべて\s*\*?\*?推定"),
        "S7 節: 試行結果と推定 Wh を混同する見出し・要約を避ける",
    ),
    (
        "FP-S7-03",
        re.compile(r"Wh.*試行平均コスト.*推定|試行平均コスト.*Wh.*推定"),
        "Wh（モデル推定）とコスト（試行平均の報告）を一括「推定」にしない",
    ),
    (
        "FP-NOTE-01",
        re.compile(r"^\s*-\s+\*\*フック:\*\*", re.MULTILINE),
        "公開稿に制作メモ（フック/約束/次の一手）が残っている",
    ),
    (
        "FP-NOTE-02",
        re.compile(r"^\s*-\s+\*\*約束:\*\*", re.MULTILINE),
        "公開稿に制作メモ（フック/約束/次の一手）が残っている",
    ),
    (
        "FP-NOTE-03",
        re.compile(r"_正本:\s*`drafts/", re.MULTILINE),
        "末尾の正本パス行は公開稿に載せない（⑭で削除）",
    ),
    (
        "FP-NOTE-04",
        re.compile(r"trusted JSON|context-only", re.IGNORECASE),
        "読者向けに trusted JSON / context-only と書かない（言い換え）",
    ),
    (
        "FP-NOTE-05",
        re.compile(r"売れる保証はせず|公開後メトリクスで検証"),
        "作り手向けメモ。有料CTAは読者便益1行に差し替え",
    ),
    (
        "FP-NOTE-06",
        re.compile(r"⑮|⑯|translation-signoff|editorial-integrity|note-readability-review"),
        "パイプライン・ゲート名は公開稿に出さない",
    ),
    (
        "FP-NOTE-07",
        re.compile(r"^\s*-\s+\*\*次の一手", re.MULTILINE),
        "制作メモラベルが残っている",
    ),
]


def lint(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8", errors="replace")
    hits = []
    for rid, pat, hint in RULES:
        for m in pat.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            hits.append({"id": rid, "line": line, "hint": hint, "match": m.group(0)[:80]})
    return hits


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--path", help="override md path")
    args = ap.parse_args()
    p = Path(args.path) if args.path else ROOT / "drafts" / f"{args.date}-note-free-draft.md"
    if not p.is_file():
        print(f"MISSING {p}")
        sys.exit(2)
    hits = lint(p)
    if hits:
        for h in hits:
            print(f"{h['id']} L{h['line']}: {h['hint']} — {h['match']!r}")
        sys.exit(1)
    print("OK")
    sys.exit(0)


if __name__ == "__main__":
    main()