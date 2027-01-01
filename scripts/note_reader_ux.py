#!/usr/bin/env python3
"""note 無料稿の読者UX仕上げ（リード軟化・有料CTA・用語補足）。事実・数値は増やさない。"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

THEME_TABLE_MARKER = "| テーマ | 出典 |"
INTUITION_MARK = "**ひとことで**"
PAID_PREVIEW_MARK = "有料回で扱うチェック例"
LEAD_COMPRESS_MARK = "詳しい採用範囲・検証の限界"
SCOPE_LINE = "採用範囲・検証の限界・本稿の対象外の詳細は **出典の前提** にまとめています。"


def _ux_config() -> dict[str, Any]:
    path = ROOT / "config" / "note-reader-ux.yaml"
    defaults: dict[str, Any] = {
        "paid_cta_preview": [
            "**データ保持条件** — 学習・再学習に社内データが使われるかの確認欄",
            "**監視失敗時の停止基準** — セーフティケース型の手動停止・再開のメモ欄",
            "**ベンチマーク検証項目** — 内部タスクの「情報完備・比較対象」の記載例",
        ],
        "micro_glossary": [],
    }
    if not path.is_file():
        return defaults
    try:
        import yaml  # type: ignore[import-untyped]

        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception:
        return defaults
    if isinstance(data, dict):
        defaults.update({k: data[k] for k in data if k in defaults})
    return defaults


def _theme_count(text: str) -> int:
    idx = text.find(THEME_TABLE_MARKER)
    if idx < 0:
        return 0
    chunk = text[idx:].split("\n##", 1)[0]
    return len(re.findall(r"^\| [^|].+ \| \[\d+\] \|", chunk, re.MULTILINE))


def _lead_month_phrase(text: str) -> str:
    m = re.search(r"【(\d{4})年(\d{1,2})月】", text)
    if m:
        return f"{m.group(1)}年{int(m.group(2))}月"
    m = re.search(r"(\d{4})-(\d{2})-\d{2}", text)
    if m:
        return f"{m.group(1)}年{int(m.group(2))}月"
    return "この時期"


def add_intuition_lead_hook(text: str) -> str:
    if INTUITION_MARK in text or "## 今日の結論" not in text:
        return text
    n = _theme_count(text)
    if n < 3:
        return text
    month = _lead_month_phrase(text)
    hook = (
        f"\n> {INTUITION_MARK} — {month}の OpenAI は、見た目は「全部エージェント」でも "
        f"**{n}本は論点が別**です。まず下の **今日の結論** で地図だけ掴み、"
        "採用範囲や検証の限界は **出典の前提** にまとめています。\n"
    )
    # リード1段落目の直前（シリーズ行の次の空行の後）
    m = re.search(r"^(\*\*シリーズ.+?\*\*.+?\n)\n", text, re.MULTILINE)
    if m:
        insert_at = m.end()
        return text[:insert_at] + hook + text[insert_at:]
    m = re.search(r"^# .+\n\n", text)
    if m:
        return text[: m.end()] + hook + text[m.end() :]
    return text.replace("## 今日の結論", hook + "\n## 今日の結論", 1)


def trim_duplicate_agent_lead(text: str) -> str:
    """「ひとことで」と直後段落で「全部エージェント」メッセージが二重になるのを防ぐ。"""
    if INTUITION_MARK not in text:
        return text
    block = re.compile(
        r"(^> \*\*ひとことで\*\* — [^\n]+\n)"
        r"^\d{4}年\d{1,2}月\d{1,2}日[^\n]*見出しだけ並べると「全部エージェント」[^\n]*\n",
        re.MULTILINE,
    )
    if block.search(text):
        return block.sub(r"\1", text, count=1)
    block2 = re.compile(
        r"(^> \*\*ひとことで\*\* — [^\n]+\n)"
        r"^[^\n]*見出しだけ並べると「全部エージェント」[^\n]*\n",
        re.MULTILINE,
    )
    return block2.sub(r"\1", text, count=1)


def trim_duplicate_scope_line(text: str) -> str:
    """「ひとことで」内と直後で出典の前提誘導が二重になるのを削る。"""
    lead = text.split("## 今日の結論")[0]
    if INTUITION_MARK not in lead:
        return text
    hook_region = lead[lead.find(INTUITION_MARK) :]
    if "出典の前提" not in hook_region:
        return text
    if SCOPE_LINE not in lead:
        return text
    # 引用内ですでに誘導しているとき、直後の同趣旨1行だけ削除
    return text.replace(f"\n{SCOPE_LINE}\n", "\n", 1)


def compress_lead_disclaimers(text: str) -> str:
    """リード中の長い採用・除外段落を出典の前提へ誘導（重複削減）。"""
    if (
        "採用範囲・検証の限界・本稿の対象外" in text
        or LEAD_COMPRESS_MARK in text
        or "## 出典の前提" not in text
    ):
        return text
    if INTUITION_MARK in text and "出典の前提" in text.split("## 今日の結論")[0]:
        return text
    pat = re.compile(
        r"^採用したのは .+?本稿では触れません。\n\n",
        re.MULTILINE | re.DOTALL,
    )
    repl = f"{SCOPE_LINE}\n\n"
    return pat.sub(repl, text, count=1)


def enhance_paid_cta(text: str) -> str:
    if PAID_PREVIEW_MARK in text:
        return text
    if "有料第" not in text and "有料" not in text:
        return text
    cfg = _ux_config()
    items = [str(x).strip() for x in (cfg.get("paid_cta_preview") or []) if x]
    if not items:
        return text
    preview = "\n".join(f"- {line}" for line in items[:3])
    block = f"\n\n**{PAID_PREVIEW_MARK}（抜粋）**\n{preview}\n"
    m = re.search(
        r"(有料第\d+回は、.+?手順化のみ）。)(\n)",
        text,
        re.DOTALL,
    )
    if m:
        return text[: m.end(1)] + block + text[m.end(1) :]
    m2 = re.search(r"(有料.+?コピペ.+?。)(\n)", text, re.DOTALL)
    if m2:
        return text[: m2.end(1)] + block + text[m2.end(1) :]
    anchor = "## ソース一覧（URL）"
    if anchor in text:
        return text.replace(anchor, block + "\n" + anchor, 1)
    return text


def apply_micro_glossary(text: str) -> str:
    cfg = _ux_config()
    entries = [e for e in (cfg.get("micro_glossary") or []) if isinstance(e, dict)]
    entries.sort(key=lambda e: len(str(e.get("pattern") or "")), reverse=True)
    out = text
    for entry in entries:
        pat_s, rep = entry.get("pattern"), entry.get("replace")
        if not pat_s or not rep:
            continue
        token = str(rep).split("（", 1)[0]
        if re.search(re.escape(token) + r"（", out):
            continue
        try:
            pat = re.compile(pat_s)
        except re.error:
            continue

        def _repl(m: re.Match[str], _rep: str = str(rep)) -> str:
            s = m.string
            end = m.end()
            if end < len(s) and s[end] == "（":
                return m.group(0)
            return _rep

        out, _ = pat.subn(_repl, out, count=1)
    return out


def lint_lead_duplicates(text: str) -> list[str]:
    """冒頭の重複表現（機械検出）。"""
    issues: list[str] = []
    if text.count(SCOPE_LINE) > 1:
        issues.append("LEAD-DUP-SCOPE: 出典の前提への誘導文が2回以上")
    lead = text.split("## 今日の結論")[0]
    if lead.count("全部エージェント") >= 2:
        issues.append("LEAD-DUP-AGENT: 「全部エージェント」の説明が冒頭で重複")
    return issues


def apply_reader_ux(text: str, *, date: str = "") -> tuple[str, dict]:
    steps: dict = {"date": date or None}
    body = add_intuition_lead_hook(text)
    steps["intuition_hook"] = INTUITION_MARK in body and INTUITION_MARK not in text
    before_trim = body
    body = trim_duplicate_agent_lead(body)
    steps["lead_deduped"] = body != before_trim
    body = compress_lead_disclaimers(body)
    body = trim_duplicate_scope_line(body)
    steps["lead_scope_deduped"] = SCOPE_LINE in body
    steps["lead_compressed"] = LEAD_COMPRESS_MARK in body and LEAD_COMPRESS_MARK not in text
    body = apply_micro_glossary(body)
    body = enhance_paid_cta(body)
    steps["paid_preview"] = PAID_PREVIEW_MARK in body
    return body, steps


def main() -> int:
    import argparse
    import sys

    ap = argparse.ArgumentParser(description="Reader UX pass on note-free-draft")
    ap.add_argument("--date", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    path = ROOT / f"drafts/{args.date}-note-free-draft.md"
    if not path.is_file():
        print(f"missing {path}", file=sys.stderr)
        return 2
    raw = path.read_text(encoding="utf-8")
    out, _ = apply_reader_ux(raw, date=args.date)
    if not args.dry_run and out != raw:
        path.write_text(out, encoding="utf-8")
    print(path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())