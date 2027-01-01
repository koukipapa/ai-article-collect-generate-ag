#!/usr/bin/env python3
"""note 稿の最終仕上げ: 用語二重括弧・引用番号・リード重複の機械修正。"""

from __future__ import annotations

import re

CITE_RUN = re.compile(r"(?:\[\d+\])+")
SOURCE_NUM = re.compile(r"(?m)^\|\s*\[(\d+)\]\s*\|")
GLOSS_DUP_BOLD = re.compile(r"\*\*([^*]+（([^）]+)）)\*\*（\2）")
GLOSS_DUP_PLAIN = re.compile(r"([^\s*（][^（\n]*（([^）]+)）)（\2）")
HEBBIA_ORPHAN = re.compile(
    r"Hebbia「40% fewer steps」は \*\*\[9\]\*\* のみの記載であり、本稿は \[7\] 単独に顧客指標を帰属しないよう引用していません。?"
)
SCOPE_SHORT = re.compile(
    r"採用範囲や検証の限界は \*\*出典の前提\*\*にまとめ[^。\n]*。?"
)


def max_source_index(text: str) -> int:
    nums = [int(m.group(1)) for m in SOURCE_NUM.finditer(text)]
    return max(nums) if nums else 0


def dedupe_double_glossary_parens(text: str) -> str:
    out = GLOSS_DUP_BOLD.sub(r"**\1**", text)
    out = GLOSS_DUP_PLAIN.sub(r"\1", out)
    out = re.sub(r"(（[^）]+）)\*\*([^ \n])", r"\1** \2", out)
    return out


def sort_adjacent_citations(text: str) -> str:
    def repl(m: re.Match[str]) -> str:
        nums = sorted({int(x) for x in re.findall(r"\[(\d+)\]", m.group(0))})
        return "".join(f"[{n}]" for n in nums)

    return CITE_RUN.sub(repl, text)


def fix_orphan_high_citations(text: str) -> str:
    """ソース一覧に無い [n] 言及を平易化（Hebbia [9] 等）。"""
    max_n = max_source_index(text)
    if max_n <= 0:
        return text
    out = text
    if max_n < 9:
        out = HEBBIA_ORPHAN.sub(
            "Hebbia「40% fewer steps」等の顧客事例指標は "
            "**本稿の対象外とした別記事**にのみ記載があり、本稿は [7] 単独に顧客指標を帰属しません。",
            out,
        )
    # 本文中の孤立 [n]（n > max_n）を警告対象に — ここでは Hebbia 文のみ自動修正
    return out


def trim_lead_scope_duplicate(text: str) -> str:
    """> ひとことで 内と直後段落で「出典の前提」誘導が二重なら段落側を削る。"""
    if "**ひとことで**" not in text or "出典の前提" not in text.split("## 今日の結論")[0]:
        return text
    parts = text.split("## 今日の結論", 1)
    if len(parts) < 2:
        return text
    lead, rest = parts
    if "出典の前提" not in lead[lead.find("ひとことで") : lead.find("ひとことで") + 500]:
        return text
    lines = lead.splitlines()
    new_lines: list[str] = []
    for line in lines:
        if line.startswith(">") or not line.strip():
            new_lines.append(line)
            continue
        stripped = SCOPE_SHORT.sub("", line).strip()
        if stripped:
            new_lines.append(stripped)
        elif not SCOPE_SHORT.search(line):
            new_lines.append(line)
    return "\n".join(new_lines) + "\n## 今日の結論" + rest


def apply_post_finish(text: str) -> tuple[str, dict]:
    meta: dict = {}
    body = dedupe_double_glossary_parens(text)
    meta["glossary_deduped"] = body != text
    body = sort_adjacent_citations(body)
    body = fix_orphan_high_citations(body)
    body = trim_lead_scope_duplicate(body)
    meta["max_source"] = max_source_index(body)
    return body, meta


def lint_post_finish(text: str) -> list[str]:
    issues: list[str] = []
    if GLOSS_DUP_BOLD.search(text) or GLOSS_DUP_PLAIN.search(text):
        issues.append("GLOSS-DUP: 括弧補足が二重化しています")
    max_n = max_source_index(text)
    for m in re.finditer(r"\[(\d+)\]", text):
        n = int(m.group(1))
        if max_n and n > max_n:
            issues.append(f"CITE-ORPHAN: [{n}] がソース一覧の最大 [{max_n}] を超えています")
            break
    lead = text.split("## 今日の結論")[0]
    if lead.count("出典の前提") >= 3:
        issues.append("LEAD-DUP-SCOPE: 出典の前提への誘導が多すぎます")
    return issues