#!/usr/bin/env python3
"""Parse note ⑮⑯ review artifacts for UI gates (PASS/FAIL, findings, rollback)."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

try:
    from note_site_target import body_synced as site_body_synced  # noqa: E402
    from note_site_target import load as load_site_target  # noqa: E402
except ImportError:
    load_site_target = None  # type: ignore[assignment,misc]
    site_body_synced = lambda _d: False  # type: ignore[assignment,misc]

VERDICT_RE = re.compile(r"Verdict:\s*\*?\*?\s*(PASS|FAIL)", re.IGNORECASE)
FINDING_HEAD_RE = re.compile(r"^###\s+((?:RR|FP|FC|SQ)-[\w-]+)", re.MULTILINE)
FINDING_LINE_RE = re.compile(r"^-\s+\*\*((?:RR|FP|FC|SQ)-[\w-]+)")


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def parse_draft_upload_report(path: Path) -> dict:
    """⑱ note-draft-upload.md → edit URL and status for UI."""
    if not path.is_file():
        return {"verdict": None, "edit_url": None, "note_id": None, "eyecatch_ok": None}
    text = _read(path)
    verdict = verdict_from_file(path)
    edit_url: str | None = None
    note_id: str | None = None
    eyecatch_ok: bool | None = None
    m = re.search(r"\*\*edit_url:\*\*\s+(\S+)", text)
    if m and m.group(1) not in ("—", "-"):
        edit_url = m.group(1).strip()
    m2 = re.search(r"\*\*note_id:\*\*\s+(\S+)", text)
    if m2 and m2.group(1) not in ("—", "-"):
        note_id = m2.group(1).strip()
    if "設定成功" in text:
        eyecatch_ok = True
    elif "未確認" in text or "失敗" in text:
        eyecatch_ok = False
    return {
        "verdict": verdict,
        "edit_url": edit_url,
        "note_id": note_id,
        "eyecatch_ok": eyecatch_ok,
    }


def verdict_from_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    text = _read(path)
    for line in text.splitlines():
        if line.strip().startswith("## Verdict"):
            m = VERDICT_RE.search(line)
            if m:
                return m.group(1).upper()
    m = VERDICT_RE.search(text)
    return m.group(1).upper() if m else None


def findings_from_file(path: Path, limit: int = 10) -> list[str]:
    if not path.is_file():
        return []
    text = _read(path)
    items: list[str] = []
    for m in FINDING_HEAD_RE.finditer(text):
        start = m.start()
        chunk = text[start : start + 400].split("\n\n")[0].replace("\n", " ").strip()
        items.append(chunk[:220] + ("…" if len(chunk) > 220 else ""))
    for line in text.splitlines():
        m = FINDING_LINE_RE.match(line.strip())
        if m:
            summary = line.strip().lstrip("- ").strip()
            if summary not in items and len(summary) < 240:
                items.append(summary)
    return items[:limit]


PASS_MEANING = {
    "pipeline_publish": (
        "公開ゲート PASS = translation-signoff・editorial-integrity・auditor 等の"
        "パイプライン成果物が揃い、構造 lint が許容範囲であること。"
        "一次 HTML の全文再検証ではありません。"
    ),
    "note_post": (
        "note 投稿ゲート = ⑭稿が存在し、⑮⑯の Verdict が PASS。"
        "readable（技術正本）との数値・URL・ラベル整合のみ。"
        "note の販売力・PV は保証しません。"
    ),
    "url_lint_16b": (
        "⑯b URL lint = HTTP 到達性のみ。"
        "ページ本文が主張を裏付けることは保証しません。"
    ),
    "fc_evidence": (
        "⑯ 根拠行 = 再現用の [Sx]・抜粋参照。"
        "エージェントが snippet / 骨子から埋める。人手の全文読了証明ではありません。"
    ),
    "sales_quality": (
        "⑯′ 販売品質 = フック・CTA・有料整合・競合差分（参考のみ）。"
        "⑯ファクト・投稿ゲートを上書きしません。FAIL でも既定では投稿をブロックしない。"
    ),
    "value_pack": (
        "⑬b 独自価値パック = 差分レポート・読者テンプレ・無料/有料表。"
        "競合 URL の自動収集は Agent 調査が必要。"
    ),
}


def _load_value_pack(date_str: str) -> dict | None:
    p = ROOT / "data" / "raw" / date_str / "note-value-pack.json"
    if not p.is_file():
        dr = ROOT / "drafts" / f"{date_str}-note-differentiation-report.md"
        if not dr.is_file():
            return None
        return {"path": str(dr.relative_to(ROOT)), "competitor_urls_filled": None}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None
    return {
        "path": data.get("paths", {}).get("differentiation"),
        "templates_path": data.get("paths", {}).get("templates"),
        "matrix_path": data.get("paths", {}).get("matrix"),
        "competitor_urls_filled": data.get("competitor_urls_filled"),
        "meta_path": str(p.relative_to(ROOT)),
    }


def _load_url_lint(date_str: str) -> dict | None:
    p = ROOT / "data" / "raw" / date_str / "note-url-lint.json"
    if not p.is_file():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None
    return {
        "path": str(p.relative_to(ROOT)),
        "report_path": data.get("report_path"),
        "all_ok": data.get("all_ok"),
        "ok_count": data.get("ok_count"),
        "fail_count": data.get("fail_count"),
        "url_count": data.get("url_count"),
        "skipped": data.get("skipped"),
    }


def build_note_gate(date_str: str) -> dict:
    rr_path = ROOT / "drafts" / f"{date_str}-note-readability-review.md"
    pp_path = ROOT / "drafts" / f"{date_str}-note-pre-publish-checklist.md"
    sq_path = ROOT / "drafts" / f"{date_str}-note-sales-quality.md"
    draft_path = ROOT / "drafts" / f"{date_str}-note-free-draft.md"
    upload_path = ROOT / "drafts" / f"{date_str}-note-draft-upload.md"
    upload_parsed = parse_draft_upload_report(upload_path)

    rv = verdict_from_file(rr_path)
    pv = verdict_from_file(pp_path)
    sv = verdict_from_file(sq_path)
    draft_ok = draft_path.is_file()

    readability = {
        "path": str(rr_path.relative_to(ROOT)) if rr_path.is_file() else None,
        "verdict": rv,
        "findings": findings_from_file(rr_path) if rv == "FAIL" else [],
    }
    pre_publish = {
        "path": str(pp_path.relative_to(ROOT)) if pp_path.is_file() else None,
        "verdict": pv,
        "findings": findings_from_file(pp_path) if pv == "FAIL" else [],
    }
    sales_quality = {
        "path": str(sq_path.relative_to(ROOT)) if sq_path.is_file() else None,
        "verdict": sv,
        "advisory": True,
        "blocks_publish": False,
        "findings": findings_from_file(sq_path) if sv == "FAIL" else [],
    }

    upload_v = upload_parsed.get("verdict") or verdict_from_file(upload_path)
    site_target = load_site_target(date_str) if load_site_target else {}
    site_edit = (site_target.get("edit_url") or "").strip()
    site_note_id = (site_target.get("note_id") or "").strip()
    resolved_edit = upload_parsed.get("edit_url") or site_edit or None
    resolved_note_id = upload_parsed.get("note_id") or site_note_id or None
    note_publish_ready = draft_ok and rv == "PASS" and pv == "PASS"
    note_draft_on_site = (
        upload_v == "PASS"
        and bool(resolved_edit or resolved_note_id)
        and site_body_synced(date_str)
    )

    rollback_active = False
    rollback_to = None
    rollback_reasons: list[str] = []

    if rv == "FAIL":
        rollback_active = True
        rollback_to = 14
        rollback_reasons.extend(readability["findings"] or ["⑮ 読みやすさ: Verdict FAIL"])
    if pv == "FAIL":
        rollback_active = True
        rollback_to = 14
        for f in pre_publish["findings"] or ["⑯ ファクト: Verdict FAIL"]:
            if f not in rollback_reasons:
                rollback_reasons.append(f)

    fc_ev_path = ROOT / "drafts" / f"{date_str}-note-fc-evidence.md"
    pp_text = _read(pp_path)
    fc_in_checklist = "## 根拠行（再現用・⑯ 付録）" in pp_text

    return {
        "date": date_str,
        "draft_exists": draft_ok,
        "note_publish_ready": note_publish_ready,
        "note_draft_on_site": note_draft_on_site,
        "site_target": site_target if site_target else None,
        "draft_upload": {
            "path": str(upload_path.relative_to(ROOT)) if upload_path.is_file() else None,
            "verdict": upload_v,
            "edit_url": resolved_edit,
            "note_id": resolved_note_id,
            "eyecatch_ok": upload_parsed.get("eyecatch_ok"),
        },
        "pass_meaning": PASS_MEANING,
        "url_lint": _load_url_lint(date_str),
        "fc_evidence": {
            "path": str(fc_ev_path.relative_to(ROOT)) if fc_ev_path.is_file() else None,
            "in_checklist": fc_in_checklist,
        },
        "value_pack": _load_value_pack(date_str),
        "rollback": {
            "active": rollback_active,
            "to_step": rollback_to,
            "reasons": rollback_reasons[:12],
            "hint": "⑭で note-free-draft を直す → ⑮ → ⑯ の順で再実行",
        },
        "readability": readability,
        "pre_publish": pre_publish,
        "sales_quality": sales_quality,
    }


def enrich_note_steps(
    note_steps: list[dict],
    date_str: str,
    session: dict | None = None,
) -> tuple[list[dict], int]:
    if session and session.get("awaiting_run"):
        out = []
        for step in note_steps:
            s = dict(step)
            s["review_verdict"] = None
            s["findings"] = []
            s["complete"] = False
            s.pop("rollback_to", None)
            out.append(s)
        return out, 0

    gate = build_note_gate(date_str)
    rv = gate["readability"]["verdict"]
    pv = gate["pre_publish"]["verdict"]
    sv = gate["sales_quality"]["verdict"]
    out = []
    done = 0
    for step in note_steps:
        s = dict(step)
        sid = s["id"]
        if sid == 15:
            s["review_verdict"] = rv
            s["findings"] = gate["readability"]["findings"]
            if rv == "PASS":
                s["complete"] = True
            elif rv == "FAIL":
                s["complete"] = False
                s["rollback_to"] = 14
            # file missing: keep complete from files only
        elif sid == 16:
            s["review_verdict"] = pv
            s["findings"] = gate["pre_publish"]["findings"]
            if pv == "PASS":
                s["complete"] = True
            elif pv == "FAIL":
                s["complete"] = False
                s["rollback_to"] = 14
        elif sid == 162:
            s["review_verdict"] = sv
            s["findings"] = gate["sales_quality"]["findings"]
            s["advisory"] = True
            if sv == "PASS":
                s["complete"] = True
            elif sv == "FAIL":
                s["complete"] = False
        if s.get("complete"):
            done += 1
        out.append(s)
    return out, done