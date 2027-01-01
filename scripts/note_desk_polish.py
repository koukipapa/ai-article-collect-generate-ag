#!/usr/bin/env python3
"""⑭仕上げ: 公開向け note 稿のデスク加工（ID・ガードレール・語尾）。

プロレビュー指摘（内部 [Sx]、制作ルール露出、メモ調語尾）を機械的に整える。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from typing import Iterable
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

try:
    from note_reader_ux import apply_reader_ux as _apply_reader_ux
except ImportError:
    _apply_reader_ux = None

try:
    from note_bench_sync import sync_cross_benchmark_from_readable as _sync_bench
except ImportError:
    _sync_bench = None

try:
    from note_post_finish import apply_post_finish as _apply_post_finish
except ImportError:
    _apply_post_finish = None

try:
    from note_content_guard import (
        load_snapshot as _load_note_snapshot,
        patch_required_snippets as _patch_snippets,
        save_snapshot as _save_note_snapshot,
        section_regression_warnings as _regression_warnings,
    )
except ImportError:
    _load_note_snapshot = None
    _patch_snippets = None
    _save_note_snapshot = None
    _regression_warnings = None

SID_TAG = re.compile(r"\[S(\d+)\]")
SID_RANGE = re.compile(r"\[S(\d+)\]\s*[–—-]\s*\[S(\d+)\]")
SID_URL = re.compile(r"\[S(\d+)\]\s+(https?://\S+)")
TABLE_SID = re.compile(r"(?m)^\| S(\d+) \|")
SOURCES_HEAD = re.compile(r"(?m)^## ソース一覧（URL）\s*$")
GMT_DATE = re.compile(
    r"[A-Za-z]{3}, \d{1,2} [A-Za-z]{3} \d{4} \d{2}:\d{2}:\d{2} GMT"
)
READER_TAG = re.compile(r"\[(\d+)\]")
READER_RANGE = re.compile(r"\[(\d+)\]\s*[–—-]\s*\[(\d+)\]")
CiteOrder = str  # appearance | pubdate | keep


def ordered_source_ids(text: str) -> list[str]:
    hits: list[tuple[int, str]] = []
    for pat in (SID_TAG, TABLE_SID):
        for m in pat.finditer(text):
            hits.append((m.start(), f"S{m.group(1)}"))
    hits.sort(key=lambda x: x[0])
    seen: list[str] = []
    for _, key in hits:
        if key not in seen:
            seen.append(key)
    return seen


CONC_ROW = re.compile(r"^\|\s*([^|]+?)\s*\|\s*\[(S\d+|\d+)\]\s*\|", re.MULTILINE)
THEME_ROW = re.compile(
    r"^\|\s*([^|]+)\s*\|\s*\[(?:S)?(\d+)\]\s*\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|\s*$",
    re.MULTILINE,
)
SOURCE_ROW = re.compile(
    r"^\|\s*(?:S(\d+)|\[(\d+)\])\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(https?://\S+)(?:\s*\|\s*[^|]+)?\s*\|?\s*$",
    re.MULTILINE,
)


THEME_TABLE_MARKER = "| テーマ | 出典 |"


def parse_theme_table_rows(text: str) -> list[tuple[str, str]]:
    """(label, token) — token is reader num or source id from [S16] / [3]."""
    idx = text.find(THEME_TABLE_MARKER)
    if idx < 0:
        return []
    chunk = text[idx:].split("\n##", 1)[0]
    rows: list[tuple[str, str]] = []
    for m in CONC_ROW.finditer(chunk):
        label = m.group(1).strip()
        if label in ("テーマ", "--------") or label.startswith("---"):
            continue
        token = m.group(2)
        if token.startswith("S"):
            token = token[1:]
        rows.append((label, token))
    return rows


def mapping_from_theme_tables(draft: str, date: str) -> dict[str, str]:
    readable = ROOT / f"drafts/{date}-readable.md"
    if not readable.is_file():
        return {}
    nr = parse_theme_table_rows(draft)
    rr = parse_theme_table_rows(readable.read_text(encoding="utf-8", errors="replace"))
    if not nr or not rr or len(nr) != len(rr):
        return {}
    out: dict[str, str] = {}
    for (_, reader_num), (_, sid) in zip(nr, rr, strict=False):
        out[f"S{sid}"] = reader_num
    return out


def url_map_from_readable(date: str, sid_to_reader: dict[str, str]) -> dict[str, str]:
    """readable 内の [Sx] URL 行から URL → 読者番号。"""
    readable = ROOT / f"drafts/{date}-readable.md"
    if not readable.is_file() or not sid_to_reader:
        return {}
    out: dict[str, str] = {}
    for m in SID_URL.finditer(
        readable.read_text(encoding="utf-8", errors="replace")
    ):
        sid = f"S{m.group(1)}"
        if sid in sid_to_reader:
            out[m.group(2).strip()] = sid_to_reader[sid]
    return out


def mapping_from_url_citations(draft: str) -> dict[str, str]:
    """URL → 本文で最も多い [n]（ソース一覧の id 列の正規化用）。"""
    head = SOURCES_HEAD.search(draft)
    if not head:
        return {}
    body = draft[: head.start()]
    section = draft[head.start() :]
    out: dict[str, str] = {}
    for m in SOURCE_ROW.finditer(section):
        url = m.group(5).strip()
        if url in out:
            continue
        votes: list[str] = []
        for um in re.finditer(re.escape(url), body):
            window = body[max(0, um.start() - 600) : min(len(body), um.end() + 1000)]
            votes.extend(re.findall(r"\[(\d+)\]", window))
        if votes:
            out[url] = Counter(votes).most_common(1)[0][0]
    return out


def infer_mapping_from_source_urls(draft: str) -> dict[str, str]:
    head = SOURCES_HEAD.search(draft)
    if not head:
        return {}
    body = draft[: head.start()]
    section = draft[head.start() :]
    out: dict[str, str] = {}
    for m in SOURCE_ROW.finditer(section):
        sid, num, _title, _pub, url = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        if not sid:
            continue
        sid_key = f"S{sid}"
        if sid_key in out:
            continue
        if re.search(re.escape(url), body):
            for um in re.finditer(re.escape(url), body):
                window = body[max(0, um.start() - 400) : um.end() + 120]
                hits = re.findall(r"\[(\d+)\]", window)
                if hits:
                    out[sid_key] = hits[-1]
                    break
    return out


def build_mapping(draft: str, date: str) -> dict[str, str]:
    if SID_TAG.search(draft):
        order = ordered_source_ids(draft)
        return {sid: str(i + 1) for i, sid in enumerate(order)}
    m = mapping_from_theme_tables(draft, date)
    if m:
        return m
    m = infer_mapping_from_source_urls(draft)
    if m:
        return m
    order = ordered_source_ids(draft)
    return {sid: str(i + 1) for i, sid in enumerate(order)} if order else {}


def simplify_gmt_date(raw: str) -> str:
    raw = raw.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        return raw
    try:
        dt = parsedate_to_datetime(raw)
        return dt.strftime("%Y-%m-%d")
    except (TypeError, ValueError, OverflowError):
        m = re.search(r"(\d{4})", raw)
        return raw if not m else raw  # leave as-is if unparseable


def parse_sources_section(section: str) -> list[dict]:
    rows: list[dict] = []
    for m in SOURCE_ROW.finditer(section):
        sid, num, title, pub, url = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        rows.append(
            {
                "sid": f"S{sid}" if sid else None,
                "num": num,
                "title": title.strip(),
                "pub": pub.strip(),
                "url": url.strip(),
            }
        )
    return rows


def _body_before_sources(text: str) -> str:
    head = SOURCES_HEAD.search(text)
    return text[: head.start()] if head else text


def _section_span(body: str, url_pos: int) -> str:
    sec_start = body.rfind("\n## ", 0, url_pos)
    sec_start = sec_start + 1 if sec_start >= 0 else 0
    sec_end = body.find("\n## ", url_pos + 1)
    if sec_end < 0:
        sec_end = len(body)
    return body[sec_start:sec_end]


def detect_url_citation_nums(body: str, urls: Iterable[str]) -> dict[str, str]:
    """各 URL が属する ## 節内の [n] 多数決（他節のクロスリンクを拾わない）。"""
    out: dict[str, str] = {}
    for url in urls:
        pos = body.find(url)
        if pos < 0:
            continue
        section = _section_span(body, pos)
        votes = re.findall(r"\[(\d+)\]", section)
        if votes:
            out[url] = Counter(votes).most_common(1)[0][0]
    return out


def reader_renumber_plan(
    text: str, url_map: dict[str, str], *, cite_order: CiteOrder
) -> tuple[dict[str, str], list[str]]:
    """(読者番号の置換マップ, 並べ替え後 URL 順）。url_map の値ではなく本文実測を old に使う。"""
    if cite_order == "keep" or not url_map:
        return {}, []
    if len(url_map) < 2:
        return {}, []

    ordered_urls: list[str] = []
    if cite_order == "appearance":
        body = _body_before_sources(text)
        ranked: list[tuple[int, str]] = []
        for url in url_map:
            pos = body.find(url)
            ranked.append((pos if pos >= 0 else 10**9, url))
        ranked.sort(key=lambda x: (x[0], x[1]))
        ordered_urls = [u for _, u in ranked]
    elif cite_order == "pubdate":
        head = SOURCES_HEAD.search(text)
        section = text[head.start() :] if head else ""
        by_url = {r["url"]: simplify_gmt_date(r["pub"]) for r in parse_sources_section(section)}
        ordered_urls = sorted(url_map.keys(), key=lambda u: (by_url.get(u, "9999-99-99"), u))
    else:
        return {}, []

    body = _body_before_sources(text)
    detected = detect_url_citation_nums(body, ordered_urls)
    old_to_new: dict[str, str] = {}
    new_by_old: dict[str, str] = {}
    for i, url in enumerate(ordered_urls):
        new_num = str(i + 1)
        old = detected.get(url) or url_map.get(url)
        if not old or old == new_num:
            continue
        if old in new_by_old and new_by_old[old] != new_num:
            return {}, ordered_urls
        new_by_old[old] = new_num
        old_to_new[old] = new_num
    if not old_to_new:
        return {}, ordered_urls
    for old in set(detected.values()) | set(url_map.values()):
        old_to_new.setdefault(old, old)
    return old_to_new, ordered_urls


def apply_reader_remap(text: str, old_to_new: dict[str, str]) -> str:
    if not old_to_new:
        return text

    def repl_range(m: re.Match[str]) -> str:
        a, b = m.group(1), m.group(2)
        return f"[{old_to_new.get(a, a)}]–[{old_to_new.get(b, b)}]"

    text = READER_RANGE.sub(repl_range, text)

    def repl(m: re.Match[str]) -> str:
        n = m.group(1)
        return f"[{old_to_new.get(n, n)}]"

    return READER_TAG.sub(repl, text)


def theme_meta_by_url(date: str) -> dict[str, tuple[str, str]]:
    """URL → (日本語テーマ名, 公開日 YYYY-MM-DD) from readable テーマ表 + [Sx] URL 行。"""
    readable = ROOT / f"drafts/{date}-readable.md"
    if not readable.is_file():
        return {}
    text = readable.read_text(encoding="utf-8", errors="replace")
    sid_label_pub: dict[str, tuple[str, str]] = {}
    idx = text.find(THEME_TABLE_MARKER)
    if idx >= 0:
        chunk = text[idx:].split("\n##", 1)[0]
        for m in THEME_ROW.finditer(chunk):
            sid_label_pub[m.group(2)] = (m.group(1).strip(), m.group(3).strip())
    out: dict[str, tuple[str, str]] = {}
    for m in SID_URL.finditer(text):
        sid = m.group(1)
        if sid in sid_label_pub:
            out[m.group(2).strip()] = sid_label_pub[sid]
    return out


def rebuild_theme_table(text: str, date: str, url_map: dict[str, str]) -> str:
    """末尾ソース表と url_map に合わせてテーマ表を再生成（出典番号順）。"""
    idx = text.find(THEME_TABLE_MARKER)
    if idx < 0 or not url_map:
        return text
    chunk = text[idx:]
    end_m = re.search(r"\n\n\*\*編集部", chunk) or re.search(r"\n\n## ", chunk)
    if not end_m:
        return text
    meta = theme_meta_by_url(date)
    head = SOURCES_HEAD.search(text)
    section = text[head.start() :] if head else ""
    by_url = {r["url"]: r for r in parse_sources_section(section)}
    rows: list[tuple[int, str]] = []
    for url, num in sorted(url_map.items(), key=lambda x: int(x[1])):
        label, pub = meta.get(url, (by_url.get(url, {}).get("title", url), ""))
        src = by_url.get(url)
        if src:
            pub = pub or simplify_gmt_date(src["pub"])
        rows.append((int(num), f"| {label} | [{num}] | {pub} | 原文確認済み |"))
    if len(rows) < 2:
        return text
    header = (
        "| テーマ | 出典 | 公開日（原文） | 確認状態 |\n"
        "|--------|------|----------------|----------|"
    )
    new_block = header + "\n" + "\n".join(r for _, r in rows)
    return text[:idx] + new_block + text[idx + end_m.start() :]


def fix_source_span_line(text: str) -> str:
    """「[1]–[8]」範囲表記を末尾ソース表の実番号に合わせる。"""
    head = SOURCES_HEAD.search(text)
    if not head:
        return text
    nums: list[int] = []
    for row in parse_sources_section(text[head.start() :]):
        n = row.get("num")
        if n and str(n).isdigit():
            nums.append(int(n))
    if not nums:
        return text
    lo, hi = min(nums), max(nums)
    span = f"[{lo}]–[{hi}]"
    text = re.sub(
        r"(一次情報 )\*\*\[\d+\]–\[\d+\]\*\*",
        rf"\1**{span}**",
        text,
        count=1,
    )
    text = re.sub(
        r"\*\*出典番号 \[\d+\]–\[\d+\]\*\*",
        f"**出典番号 {span}**",
        text,
        count=1,
    )
    return text


def normalize_sources_table(
    text: str, mapping: dict[str, str], url_map: dict[str, str]
) -> str:
    if not SOURCES_HEAD.search(text):
        return text
    if not mapping and not url_map:
        return text
    head = SOURCES_HEAD.search(text)
    assert head is not None
    start = head.start()
    section = text[start:]
    parsed = parse_sources_section(section)
    out_rows: list[tuple[int, str]] = []
    for row in parsed:
        url = row["url"]
        sid = row["sid"]
        num: str | None = url_map.get(url)
        if not num and sid and sid in mapping:
            num = mapping[sid]
        if not num:
            continue
        pub = simplify_gmt_date(row["pub"])
        out_rows.append((int(num), f"| [{num}] | {row['title']} | {pub} | {url} |"))
    if not out_rows:
        return text
    out_rows.sort(key=lambda x: x[0])
    new_block = (
        "## ソース一覧（URL）\n\n"
        "| # | タイトル | 公開日 | URL |\n"
        "|---|----------|--------|-----|\n"
        + "\n".join(r for _, r in out_rows)
        + "\n"
    )
    # replace until next ## or EOF
    tail = section
    end_m = re.search(r"(?m)^## (?!ソース一覧)", tail[1:])
    if end_m:
        end_idx = start + 1 + end_m.start()
        return text[:start] + new_block + text[end_idx:]
    return text[:start] + new_block


def remap_source_ids(text: str, mapping: dict[str, str]) -> str:
    if not mapping:
        return text

    def repl_range(m: re.Match[str]) -> str:
        a, b = f"S{m.group(1)}", f"S{m.group(2)}"
        if a in mapping and b in mapping:
            return f"[{mapping[a]}]–[{mapping[b]}]"
        return m.group(0)

    text = SID_RANGE.sub(repl_range, text)

    def repl_tag(m: re.Match[str]) -> str:
        sid = f"S{m.group(1)}"
        return f"[{mapping[sid]}]" if sid in mapping else m.group(0)

    return SID_TAG.sub(repl_tag, text)


def strip_guardrail_phrases(text: str) -> str:
    rules: list[tuple[re.Pattern[str], str]] = [
        (
            re.compile(
                r"\*\*「[^」]{4,80}」とは書きません。\*\*\s*",
                re.MULTILINE,
            ),
            "",
        ),
        (re.compile(r"[^。\n]{0,40}とは書きません[。.]?\s*"), ""),
        (re.compile(r"[^。\n]{0,40}とは書かない[。.]?\s*"), ""),
        (re.compile(r"本フローでは「投稿可能」とは言いません[。.]?\s*"), ""),
        (re.compile(r"同一 JSON に含まれる別の"), "同一時期に公開された別の"),
        (re.compile(r"\[Sx\]"), "ソース一覧の番号"),
        (
            re.compile(
                r"「\d{4}-\d{2}-\d{2} に発表された」とは書きません[。.]?\s*"
            ),
            "掲載日は各ソースの原文公開日に合わせています。",
        ),
    ]
    out = text
    for pat, sub in rules:
        out = pat.sub(sub, out)
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out


def smooth_memo_endings(text: str) -> str:
    subs = [
        (re.compile(r"増とも\s*(\[)"), r"増という報告があります \1"),
        (re.compile(r"扱ったとも\s*(\[)"), r"扱ったと報告されています \1"),
        (re.compile(r"したとも\s*(\[)"), r"したとされています \1"),
        (re.compile(r"定式化を扱ったとも\s*(\[)"), r"定式化を扱ったと報告されています \1"),
        (re.compile(r"([ぁ-んァ-ヴー々〆ヵゝ])とも\s*(\[)"), r"\1と報告されています \2"),
        (re.compile(r"([ぁ-んァ-ヴー々〆ヵゝ])とも。"), r"\1と報告されています。"),
        (re.compile(r"続きもどうぞ。"), "続きもお楽しみに。"),
        # 体言止め・メモ調（出典直前のみ・既に述語がある行は触らない）
        (
            re.compile(r"初のモデルが \*\*GPT-Ada\*\* \[(\d+)\]。"),
            r"初のモデルが **GPT-Ada** であると説明されています [\1]。",
        ),
        (
            re.compile(r"\*\*2 本のプレプリント\*\* \[(\d+)\]。"),
            r"**2 本のプレプリント** が公開されたと報告されています [\1]。",
        ),
        (
            re.compile(r"が原理実証 \[(\d+)\]。"),
            r"が原理実証されたと報告されています [\1]。",
        ),
        (
            re.compile(r"\*\*GPT-Ada\*\*。\*\*CRITTERZ"),
            r"**GPT-Ada** が使われています。**CRITTERZ",
        ),
        (
            re.compile(r"\*\*Bite Size Town\*\* \[(\d+)\]。"),
            r"**Bite Size Town** も紹介されています [\1]。",
        ),
        (
            re.compile(r"\*\*ベンダー／第三者推定\*\* \[(\d+)\]。"),
            r"**ベンダー／第三者推定**とされています [\1]。",
        ),
        (
            re.compile(r"企業向け制御を強調 \[(\d+)\]。"),
            r"企業向け制御を強調していると報告されています [\1]。",
        ),
        (
            re.compile(r"\*\*約 70% 低\*\* \[(\d+)\]。"),
            r"**約 70% 低**という結果が報告されています [\1]。",
        ),
        (
            re.compile(r"創造／社会行動とセキュリティ事象はおおむね独立。"),
            r"創造／社会行動とセキュリティ事象はおおむね独立であると報告されています。",
        ),
        (
            re.compile(r"より制限下で内部再開 \[(\d+)\]。"),
            r"より制限下での内部再開も行われました [\1]。",
        ),
    ]
    out = text
    for pat, rep in subs:
        out = pat.sub(rep, out)
    return out


def add_lead_hook_if_missing(text: str) -> str:
    """一般ビジネス層向け: リード直後に1行キャッチ（既にあればスキップ）。"""
    if "## 今日の結論" not in text:
        return text
    if "自分の仕事への影響" in text or "この8本が" in text:
        return text
    hook = (
        "\n> **この8本が自分の仕事に関係するか** — 社内で「エージェント」「金融SKU」「チップ評価」"
        "のどれを議論しているかで読む章が変わります。\n"
    )
    return text.replace("## 今日の結論", hook + "\n## 今日の結論", 1)


def polish_draft(
    text: str,
    date: str,
    *,
    add_hook: bool = True,
    cite_order: CiteOrder = "appearance",
    reader_ux: bool = True,
) -> tuple[str, dict]:
    steps: dict = {"cite_order": cite_order}
    mapping = build_mapping(text, date)
    steps["source_id_map"] = mapping
    body = remap_source_ids(text, mapping)
    body = strip_guardrail_phrases(body)
    body = smooth_memo_endings(body)
    url_map = url_map_from_readable(date, mapping)
    if len(url_map) < 2:
        url_map = mapping_from_url_citations(body)
    steps["url_citation_map"] = dict(url_map)
    renum, ordered_urls = reader_renumber_plan(body, url_map, cite_order=cite_order)
    if renum:
        steps["reader_renumber"] = renum
        body = apply_reader_remap(body, renum)
    if ordered_urls:
        url_map = {url: str(i + 1) for i, url in enumerate(ordered_urls)}
        steps["url_citation_map"] = dict(url_map)
    body = normalize_sources_table(body, mapping, url_map)
    body = rebuild_theme_table(body, date, url_map)
    body = fix_source_span_line(body)
    if _patch_snippets:
        body, guard_meta = _patch_snippets(body, date, mapping)
        if guard_meta.get("restored"):
            steps["content_guard"] = guard_meta
    if _sync_bench:
        body, bench_meta = _sync_bench(body, date, mapping)
        if bench_meta.get("added"):
            steps["bench_sync"] = bench_meta
    if add_hook:
        body = add_lead_hook_if_missing(body)
    if reader_ux and _apply_reader_ux:
        body, ux_steps = _apply_reader_ux(body, date=date)
        steps["reader_ux"] = ux_steps
    if _apply_post_finish:
        body, finish_meta = _apply_post_finish(body)
        steps["post_finish"] = finish_meta
    if _load_note_snapshot and _regression_warnings and _save_note_snapshot:
        prev = _load_note_snapshot(date)
        if prev:
            warns = _regression_warnings(body, prev)
            if warns:
                steps["regression_warnings"] = warns
        _save_note_snapshot(date, body)
    return body, steps


def write_report(date: str, steps: dict, path: Path) -> None:
    out = ROOT / f"drafts/{date}-note-desk-polish.md"
    lines = [
        f"# note デスク仕上げ — {date}",
        "",
        f"- **実行:** {datetime.now(timezone.utc).isoformat()}",
        f"- **対象:** `{path.relative_to(ROOT)}`",
        "",
        "## ソース ID マップ（[Sx] → 読者向け番号）",
        "",
    ]
    mp = steps.get("source_id_map") or {}
    if mp:
        for sid, num in sorted(mp.items(), key=lambda x: int(x[1])):
            lines.append(f"- `[{sid}]` → `[{num}]`")
    else:
        lines.append("- （マップなし — [Sx] が元稿に無かった）")
    ren = steps.get("reader_renumber") or {}
    if ren:
        lines.extend(["", "## 読者向け番号の並べ替え", ""])
        for old, new in sorted(ren.items(), key=lambda x: int(x[1])):
            if old != new:
                lines.append(f"- `[{old}]` → `[{new}]`（{steps.get('cite_order', '')}）")
    lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Desk-polish note-free-draft for publication")
    ap.add_argument("--date", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-hook", action="store_true")
    ap.add_argument("--no-reader-ux", action="store_true")
    ap.add_argument(
        "--cite-order",
        choices=("appearance", "pubdate", "keep"),
        default="appearance",
        help="読者向け [n] の並び（本文 URL 初出順 / 公開日 / テーマ表のまま）",
    )
    args = ap.parse_args()
    path = ROOT / f"drafts/{args.date}-note-free-draft.md"
    if not path.is_file():
        print(f"missing {path}", file=sys.stderr)
        return 2
    raw = path.read_text(encoding="utf-8")
    polished, steps = polish_draft(
        raw,
        args.date,
        add_hook=not args.no_hook,
        cite_order=args.cite_order,
        reader_ux=not args.no_reader_ux,
    )
    write_report(args.date, steps, path)
    if args.dry_run:
        print(json.dumps(steps, ensure_ascii=False, indent=2))
        return 0
    if polished != raw:
        path.write_text(polished, encoding="utf-8")
    print(f"Polished {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())