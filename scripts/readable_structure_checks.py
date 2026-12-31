"""Shared structural heuristics for readable.md (docs/05). Used by UI report and panel lint."""

from __future__ import annotations

import re
from typing import Callable

CheckFn = Callable[[str], bool]

# quality_review_report UI (100 pts) — aligns numeric rules with quality_panel_lint
UI_STRUCTURAL_CHECKS: list[tuple[str, int, CheckFn]] = [
    ("出典の限界", 15, lambda t: "出典の限界" in t or "一次" in t),
    ("公式と解釈の分離", 20, lambda t: "公式" in t and ("編集部" in t or "整理" in t or "考察" in t)),
    ("節ラベル（確認状態）", 10, lambda t: "確認状態" in t and "原文確認済み" in t),
    ("公開日または日付表", 10, lambda t: bool(re.search(r"20\d{2}-\d{2}-\d{2}", t))),
    ("ソース一覧", 15, lambda t: "ソース一覧" in t and "http" in t),
    (
        "数値の条件（推定・ベンチ）",
        15,
        lambda t: "推定" in t
        or "Terminal-Bench" in t
        or "ベンチ" in t
        or "数値条件" in t,
    ),
    (
        "混同防止の明示",
        10,
        lambda t: "統合" in t or "別々" in t or "別記事" in t or "独立" in t or "混同" in t,
    ),
    (
        "3軸（信頼・先進・実用）",
        5,
        lambda t: "信頼性" in t and "先進性" in t and "実用性" in t,
    ),
]


def numeric_conditions_ok(text: str) -> bool:
    if "Terminal-Bench" in text and ("推定" in text or "条件" in text):
        return True
    if ("数値条件" in text or "条件表" in text) and ("推定" in text or "ベンチ" in text):
        return True
    return bool(("推定" in text or "ベンチ" in text) and re.search(r"\[S\d+\]", text))


def score_novelty(text: str) -> int:
    if "Fusion" in text and ("Cascade" in text or "Single" in text):
        return 85
    if "先進性" in text and ("編集部" in text or "Voyager" in text or "GPT-Ada" in text):
        return 82
    return 60


def score_practicality(text: str) -> int:
    if "編集部の考察" not in text:
        return 65
    if "実用性" in text:
        return 88
    if "実務" in text:
        return 82
    return 65