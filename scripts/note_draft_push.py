#!/usr/bin/env python3
"""Step ⑱: After ⑮⑯ PASS — build eyecatch PNG and push note.com draft (save, not publish)."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from note_playwright_util import (  # noqa: E402
    PROFILE,
    NoteBrowserError,
    extract_note_id,
    launch_note_context,
    paste_body_mac,
    save_draft,
    set_eyecatch,
    wait_note_editor,
)
from note_site_target import edit_url as site_edit_url  # noqa: E402
from note_site_target import upsert_after_push  # noqa: E402
from pipeline_gates import note_gates_ok  # noqa: E402


def _reexec_venv_if_needed() -> None:
    """Use .venv when system python lacks playwright but venv has it."""
    vpy = ROOT / ".venv" / "bin" / "python3"
    if not vpy.is_file():
        return
    if Path(sys.executable).resolve() == vpy.resolve():
        return
    try:
        import playwright  # noqa: F401
        return
    except ImportError:
        pass
    probe = subprocess.run([str(vpy), "-c", "import playwright"], capture_output=True)
    if probe.returncode == 0:
        os.execv(str(vpy), [str(vpy), *sys.argv])


def parse_title(draft: str) -> str:
    for line in draft.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return "無題"


def parse_episode(draft: str) -> int:
    m = re.search(r"シリーズ第(\d+)回", draft)
    return int(m.group(1)) if m else 1


def parse_subtitle(draft: str) -> str:
    for line in draft.splitlines():
        if line.startswith("**") and "｜" in line:
            return line.strip("* ").split("｜", 1)[-1].strip()
    return "AIエージェントはどう進化するのか"


def build_eyecatch(episode: int, title: str, subtitle: str) -> Path | None:
    slug = os.environ.get("NOTE_EYECATCH_SLUG", "").strip() or f"ep{episode}"
    script = ROOT / "scripts" / "note_eyecatch_from_base.py"
    if not script.is_file():
        return None
    proc = subprocess.run(
        [
            sys.executable,
            str(script),
            "--episode",
            str(episode),
            "--title",
            title[:80],
            "--subtitle",
            subtitle[:60],
            "--slug",
            slug,
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        print(proc.stderr or proc.stdout)
        return None
    branding_png = ROOT / "drafts" / "note-branding" / f"note-echo-tonari-eyecatch-{slug}-1280x670.png"
    desktop_png = Path.home() / "Desktop" / f"note-echo-tonari-eyecatch-{slug}-1280x670.png"
    for candidate in (branding_png, desktop_png):
        if candidate.is_file():
            return candidate
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip().endswith(".png")]
    if lines:
        last = Path(lines[-1])
        return last if last.is_file() else None
    return None


def write_report(
    date: str,
    *,
    verdict: str,
    edit_url: str = "",
    note_id: str = "",
    eyecatch: str = "",
    eyecatch_ok: bool = False,
    errors: list[str] | None = None,
) -> Path:
    out = ROOT / f"drafts/{date}-note-draft-upload.md"
    errs = errors or []
    body = f"""# note 下書き反映レポート — {date}

**Verdict: {verdict}**

- **反映先:** note.com 編集画面（**公開していません**・一時保存）
- **edit_url:** {edit_url or "—"}
- **note_id:** {note_id or "—"}
- **eyecatch:** `{eyecatch or "—"}`（設定{"成功" if eyecatch_ok else "未確認／失敗"}）
- **実行時刻:** {datetime.now(timezone.utc).isoformat()}

## 前提

- `note-free-draft.md` 本文
- ⑮⑯ **Verdict: PASS**

## エラー・メモ

"""
    if errs:
        body += "\n".join(f"- {e}" for e in errs) + "\n"
    else:
        body += "- なし\n"
    out.write_text(body, encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)}")
    return out


def body_for_editor(draft: str) -> str:
    """Paste-friendly body (title line duplicated in title field)."""
    lines = draft.splitlines()
    if lines and lines[0].startswith("# "):
        rest = "\n".join(lines[1:]).lstrip("\n")
        return rest if rest.strip() else draft
    return draft


def push_draft(
    date: str,
    *,
    login_wait: int = 300,
    dry_run: bool = False,
    edit_url: str = "",
) -> int:
    ok, gate_errs = note_gates_ok(date)
    if not ok:
        write_report(date, verdict="FAIL", errors=["ゲート未達"] + gate_errs)
        return 3

    draft_path = ROOT / f"drafts/{date}-note-free-draft.md"
    draft = draft_path.read_text(encoding="utf-8")
    title = parse_title(draft)
    episode = parse_episode(draft)
    subtitle = parse_subtitle(draft)

    png = build_eyecatch(episode, title, subtitle)
    if not png:
        write_report(date, verdict="FAIL", errors=["アイキャッチ PNG 生成失敗（Pillow / note_eyecatch_from_base.py）"])
        return 1

    if dry_run:
        write_report(
            date,
            verdict="DRY-RUN",
            eyecatch=str(png),
            eyecatch_ok=True,
            errors=["dry-run: note.com にはアップロードしていません"],
        )
        return 0

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        write_report(
            date,
            verdict="FAIL",
            eyecatch=str(png),
            errors=[
                f"playwright 未インストール: {ROOT / '.venv/bin/pip'} install playwright "
                f"&& {ROOT / '.venv/bin/playwright'} install chromium",
            ],
        )
        return 4

    target_url = (
        (edit_url or "").strip()
        or site_edit_url(date)
        or os.environ.get("NOTE_EDIT_URL", "").strip()
        or os.environ.get("NOTE_NEW_EDITOR_URL", "https://note.com/n/new")
    )
    editor_body = body_for_editor(draft)
    errs: list[str] = []
    edit_url = ""
    note_id = ""
    eyecatch_ok = False
    saved = False

    try:
        with sync_playwright() as pw:
            context = launch_note_context(pw, headless=False)
            page = context.pages[0] if context.pages else context.new_page()
            page.goto(target_url, wait_until="domcontentloaded", timeout=120_000)
            if not wait_note_editor(page, login_wait=login_wait):
                context.close()
                write_report(
                    date,
                    verdict="FAIL",
                    eyecatch=str(png),
                    errors=[
                        "note ログインまたは編集画面のタイムアウト",
                        f"プロファイル: {PROFILE}",
                        "ブラウザで note にログインしてから再実行",
                    ],
                )
                return 2

            try:
                paste_body_mac(page, editor_body)
            except Exception as exc:  # noqa: BLE001
                errs.append(f"本文貼り付け: {exc}")

            try:
                for sel in ('input[placeholder*="タイトル"]', '[data-testid*="title"]'):
                    loc = page.locator(sel).first
                    if loc.count() and loc.is_visible(timeout=1500):
                        loc.fill(title[:100])
                        break
            except Exception:
                pass

            eyecatch_ok = set_eyecatch(page, png)
            if not eyecatch_ok:
                errs.append("アイキャッチ UI が見つからない（下書きのみ保存を試行）")

            saved = save_draft(page)
            if not saved:
                errs.append("「一時保存」ボタンが見つからない")

            page.wait_for_timeout(2000)
            edit_url = page.url
            note_id = extract_note_id(edit_url) or ""

            shot = ROOT / ".prototype" / f"note-draft-push-{date}.png"
            shot.parent.mkdir(parents=True, exist_ok=True)
            try:
                page.screenshot(path=str(shot), full_page=True)
            except Exception:
                pass
            if note_id and edit_url:
                subprocess.run(["open", edit_url], check=False)
            context.close()
    except NoteBrowserError as exc:
        write_report(
            date,
            verdict="FAIL",
            eyecatch=str(png),
            errors=[str(exc)],
        )
        return 2

    if note_id and saved:
        verdict = "PASS"
    elif note_id and not saved:
        verdict = "FAIL"
    else:
        verdict = "FAIL"

    final_url = edit_url or target_url
    write_report(
        date,
        verdict=verdict,
        edit_url=final_url,
        note_id=note_id,
        eyecatch=str(png),
        eyecatch_ok=eyecatch_ok,
        errors=errs or None,
    )
    if final_url or note_id:
        upsert_after_push(
            date,
            edit_url=final_url,
            note_id=note_id,
            body_synced=verdict == "PASS",
        )
    return 0 if verdict == "PASS" else 1


def main() -> None:
    from note_playwright_util import ensure_playwright_env  # noqa: E402

    ensure_playwright_env()
    _reexec_venv_if_needed()
    p = argparse.ArgumentParser(description="Push note free draft + eyecatch to note.com as saved draft")
    p.add_argument("--date", required=True)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--login-wait", type=int, default=int(os.environ.get("NOTE_LOGIN_WAIT", "300")))
    p.add_argument(
        "--edit-url",
        default="",
        help="既存下書きの editor URL（空なら新規 n/new）",
    )
    args = p.parse_args()
    raise SystemExit(
        push_draft(
            args.date,
            login_wait=args.login_wait,
            dry_run=args.dry_run,
            edit_url=args.edit_url,
        )
    )


if __name__ == "__main__":
    main()