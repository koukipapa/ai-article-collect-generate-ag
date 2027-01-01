#!/usr/bin/env python3
"""横断ベンチマーク表を readable 正本と同期（転記漏れ防止）。"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CROSS_HEADING_RE = re.compile(r"(?m)^## ベンチマークと数値条件")
TABLE_ROW_RE = re.compile(
    r"^\|\s*([^|]+?)\s*\|\s*(\[(?:S\d+|\d+)\])\s*\|\s*([^|]*)\|\s*([^|]*)\|\s*([^|]*)(?:\|\s*([^|]*)\|?)?\s*$"
)
SID_IN_BRACKET = re.compile(r"\[S(\d+)\]")
SID_URL = re.compile(r"\[S(\d+)\]\s+(https?://\S+)")
DRAFT_SOURCE_ROW = re.compile(
    r"^\|\s*\[(\d+)\]\s*\|.+?\|\s*(https?://\S+)\s*\|",
    re.MULTILINE,
)


def _section_slice(text: str, heading_pat: re.Pattern[str]) -> str | None:
    m = heading_pat.search(text)
    if not m:
        return None
    rest = text[m.start() :]
    end = re.search(r"\n## ", rest[1:])
    if end:
        return rest[: end.start() + 1]
    return rest


def _parse_table_rows(section: str) -> list[tuple[str, list[str]]]:
    """[(claim_key, cells without leading claim)]"""
    rows: list[tuple[str, list[str]]] = []
    for line in section.splitlines():
        if not line.startswith("|") or "---" in line or "主張" in line:
            continue
        m = TABLE_ROW_RE.match(line)
        if not m:
            continue
        claim = m.group(1).strip()
        cells = [m.group(i).strip() for i in range(2, 7) if m.group(i) is not None]
        rows.append((claim, cells))
    return rows


def _claim_key(claim: str) -> str:
    return re.sub(r"\s+", "", claim)[:24]


def sid_map_with_urls(date: str, draft: str, base: dict[str, str]) -> dict[str, str]:
    """テーマ表ズレを避けるため、URL 一致で [Sx]→[n] を上書き。"""
    out = dict(base)
    url_to_num: dict[str, str] = {}
    for m in DRAFT_SOURCE_ROW.finditer(draft):
        url_to_num[m.group(2).rstrip("/")] = m.group(1)
    readable_path = ROOT / f"drafts/{date}-readable.md"
    if not readable_path.is_file():
        return out
    text = readable_path.read_text(encoding="utf-8", errors="replace")
    for m in SID_URL.finditer(text):
        sid = f"S{m.group(1)}"
        url = m.group(2).rstrip("/")
        if url in url_to_num:
            out[sid] = url_to_num[url]
    return out


def _remap_cite(cite: str, sid_to_reader: dict[str, str]) -> str:
    def repl(m: re.Match[str]) -> str:
        sid = f"S{m.group(1)}"
        num = sid_to_reader.get(sid, m.group(1))
        return f"[{num}]"

    return SID_IN_BRACKET.sub(repl, cite)


def _readable_to_note_row(
    claim: str, cells: list[str], sid_to_reader: dict[str, str]
) -> str:
    cite = _remap_cite(cells[0], sid_to_reader)
    bench = cells[1] if len(cells) > 0 else ""
    compare = cells[2] if len(cells) > 1 else ""
    extra = "；".join(c for c in cells[3:] if c)
    remark = extra if extra else "—"
    return f"| {claim} | {cite} | {bench} | {compare} | {remark} |"


def _normalize_claim_key(claim: str) -> str:
    c = re.sub(r"\s+", "", claim)
    for ch in ("上限", "／", "/"):
        c = c.replace(ch, "")
    return c[:28]


def sync_cross_benchmark_from_readable(
    draft: str, date: str, sid_to_reader: dict[str, str]
) -> tuple[str, dict]:
    """readable 数値条件表を正本に横断表を丸ごと再生成（転記漏れ・二重行を防ぐ）。"""
    meta: dict = {"rebuilt": False, "row_count": 0, "skipped": False}
    readable_path = ROOT / f"drafts/{date}-readable.md"
    if not readable_path.is_file() or not CROSS_HEADING_RE.search(draft):
        meta["skipped"] = True
        return draft, meta

    r_sec = _section_slice(
        readable_path.read_text(encoding="utf-8", errors="replace"),
        re.compile(r"(?m)^## ベンチマークと数値条件"),
    )
    d_sec = _section_slice(draft, CROSS_HEADING_RE)
    if not r_sec or not d_sec:
        meta["skipped"] = True
        return draft, meta

    r_rows = _parse_table_rows(r_sec)
    if not r_rows:
        return draft, meta

    sid_to_reader = sid_map_with_urls(date, draft, sid_to_reader)

    by_key: dict[str, str] = {}
    for claim, cells in r_rows:
        by_key[_normalize_claim_key(claim)] = _readable_to_note_row(claim, cells, sid_to_reader)
    row_lines = list(by_key.values())
    meta["row_count"] = len(row_lines)
    meta["rebuilt"] = True

    header = (
        "| 主張 | 出典 | ベンチ／範囲 | 比較 | 備考 |\n"
        "|------|------|--------------|------|------|"
    )
    foot_idx = d_sec.find("**編集部の考察")
    head_lines: list[str] = []
    for line in d_sec.splitlines():
        if line.startswith("|"):
            break
        if line.strip():
            head_lines.append(line)
    prefix = "\n".join(head_lines).rstrip() + "\n\n"
    suffix = d_sec[foot_idx:] if foot_idx >= 0 else ""
    new_sec = f"{prefix}{header}\n" + "\n".join(row_lines) + "\n\n" + suffix
    return draft.replace(d_sec, new_sec.strip() + "\n", 1), meta


REQUIRED_CLAIM_SUBSTRINGS = (
    "Codex スループット",
    "コスト約 70%",
    "金融検索インデックス",
    "IM2",
)


def lint_cross_table_coverage(draft: str, date: str | None = None) -> list[str]:
    """横断表に readable で必須の行ラベルが含まれるか（date 指定時のみ）。"""
    issues: list[str] = []
    if not date:
        return issues
    sec = _section_slice(draft, CROSS_HEADING_RE)
    if not sec:
        issues.append("BENCH-MISSING-SECTION: 横断ベンチマーク節がない")
        return issues
    blob = sec
    for needle in REQUIRED_CLAIM_SUBSTRINGS:
        if needle not in blob:
            issues.append(f"BENCH-ROW-MISSING: 横断表に「{needle}」行がない")
    return issues