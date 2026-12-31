#!/usr/bin/env python3
"""Shared Playwright helpers for note.com editor (eyecatch, save draft)."""

from __future__ import annotations

import os
import re
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PROFILE = Path(os.environ.get("NOTE_PLAYWRIGHT_PROFILE", str(Path.home() / ".note-playwright-profile"))).expanduser()


def ensure_playwright_env() -> None:
    """Prefer project-local browsers (desktop app), not Cursor agent sandbox cache."""
    local_browsers = ROOT / ".playwright-browsers"
    if local_browsers.is_dir():
        os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(local_browsers))


def reclaim_stale_note_browser() -> None:
    """Close orphaned Playwright Chrome for Testing using NOTE profile (not daily Chrome)."""
    if os.environ.get("NOTE_PLAYWRIGHT_NO_RECLAIM", "").strip():
        return
    needle = str(PROFILE)
    proc = subprocess.run(["pgrep", "-lf", needle], capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        return
    for line in (proc.stdout or "").splitlines():
        if "Chrome for Testing" not in line and "playwright" not in line.lower():
            continue
        pid = line.split(None, 1)[0]
        if pid.isdigit():
            subprocess.run(["kill", pid], check=False)
    time.sleep(1.5)


class NoteBrowserError(RuntimeError):
    """Playwright could not start a persistent note profile browser."""


def profile_lock_path() -> Path:
    return PROFILE / "SingletonLock"


def profile_busy_message() -> str:
    return (
        f"プロファイル {PROFILE} が別の Chrome で使用中です。"
        " note 用に開いた Chrome をすべて閉じてから再実行してください。"
    )


def launch_note_context(playwright, *, headless: bool = False):
    """Persistent context for note.com — retries once if profile was briefly locked."""
    ensure_playwright_env()
    opts = {
        "headless": headless,
        "viewport": {"width": 1440, "height": 900},
        "locale": "ja-JP",
    }
    last_err: Exception | None = None
    for attempt in range(2):
        if attempt:
            reclaim_stale_note_browser()
            if profile_lock_path().exists():
                time.sleep(2)
        try:
            use_channel = os.environ.get("NOTE_PLAYWRIGHT_CHANNEL", "chromium").strip()
            if use_channel and use_channel != "chromium":
                return playwright.chromium.launch_persistent_context(
                    str(PROFILE),
                    channel=use_channel,
                    **opts,
                )
            return playwright.chromium.launch_persistent_context(str(PROFILE), **opts)
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            msg = str(exc).lower()
            busy = (
                "existing browser session" in msg
                or "singlet" in msg
                or "ロック" in msg
                or "target page, context or browser has been closed" in msg
                or profile_lock_path().exists()
            )
            if busy and attempt == 0:
                reclaim_stale_note_browser()
                continue
            if busy:
                raise NoteBrowserError(profile_busy_message()) from exc
            raise
    raise NoteBrowserError(profile_busy_message()) from last_err


def extract_note_id(url: str) -> str | None:
    m = re.search(r"/notes/(n[a-z0-9]+)", url)
    return m.group(1) if m else None


def wait_note_editor(page, login_wait: int = 300) -> bool:
    deadline = time.time() + login_wait
    while time.time() < deadline:
        if page.locator('[contenteditable="true"]').count() >= 1:
            return True
        if page.get_by_role("button", name="公開設定").count():
            return True
        if "login" not in page.url.lower() and "mfa" not in page.url.lower():
            if page.get_by_text("アイキャッチ", exact=False).count():
                return True
        time.sleep(2)
    return False


def set_eyecatch(page, img: Path) -> bool:
    page.wait_for_timeout(1500)
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(400)
    for menu in ("記事設定", "設定", "その他"):
        try:
            b = page.get_by_role("button", name=menu).first
            if b.is_visible(timeout=1200):
                b.click()
                page.wait_for_timeout(600)
        except Exception:
            pass
    for t in (
        "アイキャッチ画像を設定",
        "アイキャッチ画像",
        "アイキャッチ",
        "見出し画像",
        "画像を選択",
        "画像をアップロード",
        "カバー画像",
    ):
        try:
            el = page.get_by_text(t, exact=False).first
            if el.is_visible(timeout=1000):
                el.click(timeout=3000)
                page.wait_for_timeout(800)
                break
        except Exception:
            pass
    for i in range(page.locator('input[type="file"]').count()):
        try:
            page.locator('input[type="file"]').nth(i).set_input_files(str(img), timeout=12_000)
            page.wait_for_timeout(3000)
            return True
        except Exception:
            continue
    try:
        with page.expect_file_chooser(timeout=5000) as fc_info:
            page.locator("button").filter(has_text="画像").first.click(timeout=2500)
        fc_info.value.set_files(str(img))
        page.wait_for_timeout(3000)
        return True
    except Exception:
        return False


def save_draft(page) -> bool:
    for name in ("一時保存", "下書き保存", "更新する", "更新", "保存する", "保存"):
        try:
            b = page.get_by_role("button", name=name).first
            if b.is_visible(timeout=2000) and b.is_enabled():
                b.click()
                page.wait_for_timeout(4000)
                return True
        except Exception:
            continue
    return False


def paste_body_mac(page, text: str) -> None:
    import subprocess

    subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=False)
    page.locator('[contenteditable="true"]').first.click(timeout=8000)
    page.wait_for_timeout(300)
    page.keyboard.press("Meta+A")
    page.keyboard.press("Backspace")
    page.wait_for_timeout(200)
    page.keyboard.press("Meta+V")
    page.wait_for_timeout(1500)