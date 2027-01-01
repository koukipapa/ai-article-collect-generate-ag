#!/usr/bin/env python3
"""公開向け note 稿のデスク品質ゲート（プロ10名指摘の機械チェック）。"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RULES: list[tuple[str, re.Pattern[str], str]] = [
    (
        "DESK-01",
        re.compile(r"\[S\d+\]"),
        "内部ソース ID [Sx] が残っています — note_desk_polish.py を実行",
    ),
    (
        "DESK-01b",
        re.compile(r"(?m)^\| S\d+ \|"),
        "ソース一覧の id 列に Sx が残っています — note_desk_polish.py を実行",
    ),
    (
        "DESK-02",
        re.compile(r"とは書きません|とは書かない"),
        "制作ガードレール（〜とは書きません）が本文に漏れています",
    ),
    (
        "DESK-03",
        re.compile(r"[^。]\s*とも。(?!\s*$)"),
        "メモ調の語尾「〜とも。」が残っています — デスク仕上げで整える",
    ),
    (
        "DESK-04",
        re.compile(r"trusted JSON|context-only|⑮|⑯|translation-signoff", re.I),
        "パイプライン内部語が残っています",
    ),
    (
        "DESK-05",
        re.compile(r"^\s*-\s+\*\*フック:\*\*", re.M),
        "制作メモ（フック:）が残っています",
    ),
    (
        "DESK-06",
        re.compile(r"(?m)^\| id \| タイトル \|"),
        "ソース一覧ヘッダが旧形式（id / 言語列）— note_desk_polish.py を実行",
    ),
    (
        "DESK-07",
        re.compile(r"[A-Za-z]{3}, \d{1,2} [A-Za-z]{3} \d{4} \d{2}:\d{2}:\d{2} GMT"),
        "ソース一覧の公開日が GMT 表記のまま — note_desk_polish.py を実行",
    ),
    (
        "DESK-08",
        re.compile(r"同一 JSON"),
        "パイプライン内部語「同一 JSON」— note_desk_polish.py を実行",
    ),
    (
        "DESK-09",
        re.compile(r"\[Sx\]"),
        "内部表記 [Sx] が残っています — note_desk_polish.py を実行",
    ),
    (
        "GUARD-01",
        re.compile(r"\]\(https?://[^)]+\)\s+「"),
        "一次リンク行の直後に本文が誤結合 — note_content_guard / desk polish を再実行",
    ),
]


def lint_text(text: str, date: str | None = None) -> list[dict]:
    hits: list[dict] = []
    try:
        from note_reader_ux import lint_lead_duplicates

        for msg in lint_lead_duplicates(text):
            code, _, desc = msg.partition(": ")
            hits.append(
                {
                    "id": code or "LEAD-DUP",
                    "line": 1,
                    "hint": desc or msg,
                    "match": msg[:80],
                }
            )
    except ImportError:
        pass
    try:
        from note_post_finish import lint_post_finish

        for msg in lint_post_finish(text):
            code, _, desc = msg.partition(": ")
            hits.append(
                {
                    "id": code or "POST-FINISH",
                    "line": 1,
                    "hint": desc or msg,
                    "match": msg[:80],
                }
            )
    except ImportError:
        pass
    try:
        from note_bench_sync import lint_cross_table_coverage

        for msg in lint_cross_table_coverage(text, date):
            code, _, desc = msg.partition(": ")
            hits.append(
                {
                    "id": code or "BENCH-REG",
                    "line": 1,
                    "hint": desc or msg,
                    "match": msg[:80],
                }
            )
    except ImportError:
        pass
    # ソース一覧以降は URL 表のみ — そこでも [Sx] 禁止
    for rid, pat, hint in RULES:
        for m in pat.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            hits.append(
                {
                    "id": rid,
                    "line": line,
                    "hint": hint,
                    "match": m.group(0)[:100],
                }
            )
    return hits


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--path", help="override md path")
    args = ap.parse_args()
    path = Path(args.path) if args.path else ROOT / f"drafts/{args.date}-note-free-draft.md"
    if not path.is_file():
        print(f"MISSING {path}", file=sys.stderr)
        return 2
    hits = lint_text(path.read_text(encoding="utf-8", errors="replace"), date=args.date)
    if hits:
        for h in hits[:30]:
            print(f"{h['id']} L{h['line']}: {h['match']!r} — {h['hint']}")
        print(f"FAIL ({len(hits)} hits)")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())