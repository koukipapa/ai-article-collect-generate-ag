#!/usr/bin/env python3
"""Build JSON quality / trust report for prototype UI (docs/05 + readable)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

from readable_structure_checks import (  # noqa: E402
    UI_STRUCTURAL_CHECKS,
    numeric_conditions_ok,
    score_novelty,
    score_practicality,
)

STRUCTURAL_CHECKS = UI_STRUCTURAL_CHECKS


def _verdict_pass(path: Path) -> bool | None:
    if not path.is_file():
        return None
    return "Verdict: PASS" in path.read_text(encoding="utf-8", errors="replace")


def _count_urls_in_readable(text: str) -> int:
    return len(re.findall(r"https://[^\s\)|]+", text))


def _count_sx(text: str) -> int:
    return len(set(re.findall(r"\[S(\d+)\]", text)))


def build_report_reset_placeholder(date_str: str) -> dict:
    """UI session reset: do not show scores from stale disk artifacts."""
    msg = (
        "リセット済みのため、査読スコアは表示しません。"
        " 一気通貫を実行して今回の成果物ができたあとに再集計されます。"
    )
    pending_checks = [
        {"id": "fact", "label": "事実確認", "status": "pending"},
        {"id": "source", "label": "原文との一致", "status": "pending"},
        {"id": "numeric", "label": "数値の検証", "status": "pending"},
        {"id": "third_party", "label": "第三者検証", "status": "pending"},
        {"id": "novelty", "label": "技術の新規性", "status": "pending"},
        {"id": "apply", "label": "個人開発への応用", "status": "pending"},
    ]
    return {
        "date": date_str,
        "suppressed": True,
        "has_readable": False,
        "readable_path": None,
        "publish_gate": False,
        "gates": {
            "translation_signoff": None,
            "editorial_integrity": None,
            "auditor": None,
            "sources_trusted": None,
        },
        "structural": {"score": None, "points": 0, "max": 100, "checks": []},
        "axes": None,
        "axes_average": None,
        "overall_trust_score": None,
        "score_note": msg,
        "third_party": {"status": "pending", "label": "未集計（リセット中）"},
        "checks": pending_checks,
        "fixes": [msg],
        "body_verified_sections": 0,
    }


def build_report(date_str: str, session: dict | None = None) -> dict:
    if session and session.get("awaiting_run"):
        return build_report_reset_placeholder(date_str)
    readable = ROOT / "drafts" / f"{date_str}-readable.md"
    signoff = ROOT / "drafts" / f"{date_str}-translation-signoff.md"
    eic = ROOT / "drafts" / f"{date_str}-editorial-integrity.md"
    audit = ROOT / "audits" / f"{date_str}-report.md"
    third = ROOT / "data" / "raw" / date_str / "third-party-context.md"
    trusted = ROOT / "data" / "raw" / date_str / "sources-trusted.json"

    has_readable = readable.is_file()
    text = readable.read_text(encoding="utf-8", errors="replace") if has_readable else ""

    gates = {
        "translation_signoff": _verdict_pass(signoff),
        "editorial_integrity": _verdict_pass(eic),
        "auditor": _verdict_pass(audit),
        "sources_trusted": trusted.is_file(),
    }
    publish_gate = all(v is True for v in gates.values())

    struct_rows = []
    struct_total = 0
    struct_max = sum(c[1] for c in STRUCTURAL_CHECKS)
    fixes: list[str] = []
    for name, pts, fn in STRUCTURAL_CHECKS:
        ok = fn(text) if has_readable else False
        got = pts if ok else 0
        struct_total += got
        struct_rows.append({"name": name, "max": pts, "got": got, "pass": ok})
        if not ok and has_readable:
            fixes.append(f"readable: 「{name}」ブロックを満たしていません")

    structural_pct = round(100 * struct_total / struct_max) if struct_max else 0

    body_verified = text.count("原文確認済み") if has_readable else 0
    third_text = third.read_text(encoding="utf-8", errors="replace") if third.is_file() else ""
    third_cross = "cross-check" in third_text.lower() or "Harbor" in third_text or "hub.harborframework" in third_text

    if not third.is_file():
        third_status = "missing"
        third_label = "未実施"
    elif third_cross:
        third_status = "supplemental"
        third_label = "外部ベンチ補助照合（成功率のみ・独立再現ではない）"
    else:
        third_status = "context_only"
        third_label = "二次メモのみ"

    if gates["auditor"] is not True:
        fixes.append("auditor が PASS になるまで公開ゲート不可")
    if third_status == "missing":
        fixes.append("third_party_context.py を実行（ステップ12）")
    if has_readable and body_verified < 3:
        fixes.append("各節に「確認状態: 原文確認済み」などのラベルを付与")

    fact_ok = has_readable and gates["translation_signoff"] is True and gates["auditor"] is True
    numeric_ok = has_readable and numeric_conditions_ok(text)
    source_ok = has_readable and _count_urls_in_readable(text) >= 5 and _count_sx(text) >= 5

    axes = {
        "trustworthiness": {
            "label": "信頼性",
            "score": min(
                100,
                (90 if publish_gate else 50)
                + (5 if structural_pct >= 95 else 0)
                + (5 if body_verified >= 5 else 0),
            ),
            "note": "監査3ゲート＋原文ラベル＋構造lint",
        },
        "novelty": {
            "label": "先進性",
            "score": score_novelty(text) if has_readable else 60,
            "note": "ソース内の技術の位置づけ（編集整理）",
        },
        "practicality": {
            "label": "実用性",
            "score": score_practicality(text) if has_readable else 65,
            "note": "考察節の応用メモ",
        },
    }
    axes_avg = round(sum(a["score"] for a in axes.values()) / 3)

    score_note = ""
    if not has_readable:
        overall_trust = None
        score_note = (
            f"{date_str} には完成稿 readable がありません。"
            " スコアは算出しません。対象日を記事がある日（例: 2026-12-27）に変更してください。"
        )
        fixes.insert(0, score_note)
    else:
        overall_trust = round(0.45 * (100 if publish_gate else 40) + 0.35 * structural_pct + 0.2 * axes_avg)

    checks_ui = [
        {"id": "fact", "label": "事実確認", "status": "pass" if fact_ok else "fail" if has_readable else "pending"},
        {"id": "source", "label": "原文との一致", "status": "pass" if source_ok else "warn" if has_readable else "pending"},
        {"id": "numeric", "label": "数値の検証", "status": "pass" if numeric_ok else "warn" if has_readable else "pending"},
        {"id": "third_party", "label": "第三者検証", "status": "warn" if third_cross else "pending" if third.is_file() else "fail"},
        {"id": "novelty", "label": "技術の新規性", "status": "pass" if axes["novelty"]["score"] >= 80 else "warn"},
        {"id": "apply", "label": "個人開発への応用", "status": "pass" if axes["practicality"]["score"] >= 80 else "recommend"},
    ]

    return {
        "date": date_str,
        "has_readable": has_readable,
        "readable_path": str(readable.relative_to(ROOT)) if has_readable else None,
        "publish_gate": publish_gate,
        "gates": gates,
        "structural": {"score": structural_pct, "points": struct_total, "max": struct_max, "checks": struct_rows},
        "axes": axes,
        "axes_average": axes_avg,
        "overall_trust_score": overall_trust,
        "score_note": score_note,
        "third_party": {"status": third_status, "label": third_label},
        "checks": checks_ui,
        "fixes": fixes[:8],
        "body_verified_sections": body_verified,
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    report = build_report(args.date)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"trust={report['overall_trust_score']} publish_gate={report['publish_gate']}")
    sys.exit(0)


if __name__ == "__main__":
    main()