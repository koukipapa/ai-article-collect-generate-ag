"""Shared gate checks for pipeline scripts."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verdict_pass(path: Path) -> bool:
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    return "Verdict: PASS" in text or "Verdict: **PASS**" in text


def article_gates_ok(date: str) -> tuple[bool, list[str]]:
    errs: list[str] = []
    if not (ROOT / "drafts" / f"{date}-readable.md").is_file():
        errs.append("readable なし")
    for label, rel in (
        ("signoff", f"drafts/{date}-translation-signoff.md"),
        ("eic", f"drafts/{date}-editorial-integrity.md"),
        ("audit", f"audits/{date}-report.md"),
    ):
        if not verdict_pass(ROOT / rel):
            errs.append(f"{label} PASS なし")
    return (len(errs) == 0, errs)


def applied_signoff_ok(date: str) -> bool:
    p = ROOT / f"drafts/{date}-applied-signoff.md"
    return verdict_pass(p)


def applied_articles_ready(date: str, min_count: int = 1) -> bool:
    d = ROOT / "drafts" / date / "applied"
    if not d.is_dir():
        return False
    ok = 0
    for f in sorted(d.glob("applied-*.md")):
        text = f.read_text(encoding="utf-8", errors="replace")
        if "writer が執筆" in text or "（applied-article-writer" in text:
            continue
        if len(text.strip()) > 400:
            ok += 1
    return ok >= min_count


def note_gates_ok(date: str) -> tuple[bool, list[str]]:
    errs: list[str] = []
    if not (ROOT / "drafts" / f"{date}-note-free-draft.md").is_file():
        errs.append("note-free-draft なし")
    if not verdict_pass(ROOT / f"drafts/{date}-note-readability-review.md"):
        errs.append("⑮ readability PASS なし")
    if not verdict_pass(ROOT / f"drafts/{date}-note-pre-publish-checklist.md"):
        errs.append("⑯ pre-publish PASS なし")
    return (len(errs) == 0, errs)