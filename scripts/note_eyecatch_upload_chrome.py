#!/usr/bin/env python3
"""Upload note eyecatches using the user's Chrome Default profile (Chrome must quit first)."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

CHROME_USER_DATA = Path.home() / "Library/Application Support/Google/Chrome"
DESKTOP = Path.home() / "Desktop"

JOBS = [
    ("nfc7c5787223b", DESKTOP / "note-echo-tonari-eyecatch-1280x670.png"),
    ("nb20fcbcf83ad", DESKTOP / "note-echo-tonari-eyecatch-ep2-qubot-1280x670.png"),
]


def chrome_running() -> bool:
    r = subprocess.run(["pgrep", "-x", "Google Chrome"], capture_output=True)
    return r.returncode == 0


def quit_chrome() -> None:
    subprocess.run(
        ["osascript", "-e", 'tell application "Google Chrome" to quit'],
        check=False,
    )
    for _ in range(40):
        if not chrome_running():
            return
        time.sleep(0.25)
    subprocess.run(["killall", "Google Chrome"], check=False)
    time.sleep(1)


def upload_one(page, note_id: str, img: Path) -> bool:
    url = f"https://note.com/notes/{note_id}/edit"
    print(f"--- {url}")
    page.goto(url, wait_until="domcontentloaded", timeout=120_000)
    for _ in range(60):
        if "login" not in page.url and "mfa" not in page.url:
            break
        time.sleep(2)
        page.goto(url, wait_until="domcontentloaded", timeout=120_000)
    if "login" in page.url:
        print("Still on login — session missing")
        return False

    page.wait_for_timeout(3000)

    # Open eyecatch / cover settings (note editor variants)
    for sel in (
        'button[aria-label*="アイキャッチ"]',
        'button:has-text("アイキャッチ")',
        'text=アイキャッチ画像',
        'text=見出し画像',
        'text=画像を選択',
        'text=カバー画像',
        '[data-testid*="eyecatch"]',
        'div[class*="Eyecatch"]',
        'div[class*="eyecatch"]',
    ):
        try:
            loc = page.locator(sel).first
            if loc.count() and loc.is_visible(timeout=1500):
                loc.click(timeout=5000)
                page.wait_for_timeout(800)
                break
        except Exception:
            pass

    # Click area above title (common hit target)
    try:
        page.mouse.click(720, 180)
        page.wait_for_timeout(500)
    except Exception:
        pass

    file_set = False
    inputs = page.locator('input[type="file"]')
    n = inputs.count()
    print(f"file inputs: {n}")
    for i in range(n):
        try:
            inputs.nth(i).set_input_files(str(img), timeout=15_000)
            file_set = True
            print(f"set file: {img.name}")
            break
        except Exception as exc:
            print(f"input {i} failed: {exc}")
    if not file_set:
        # Last resort: create input via chooser
        try:
            with page.expect_file_chooser(timeout=8000) as fc_info:
                page.get_by_text("画像", exact=False).first.click(timeout=3000)
            fc_info.value.set_files(str(img))
            file_set = True
        except Exception as exc:
            print(f"file chooser failed: {exc}")

    page.wait_for_timeout(3500)

    for name in ("更新する", "更新", "保存する", "保存", "記事を更新"):
        try:
            b = page.get_by_role("button", name=name).first
            if b.is_visible(timeout=2000) and b.is_enabled():
                b.click()
                print(f"clicked {name}")
                page.wait_for_timeout(4000)
                return file_set
        except Exception:
            continue
    return file_set


def main() -> int:
    from playwright.sync_api import sync_playwright

    for _id, img in JOBS:
        if not img.is_file():
            print(f"Missing {img}")
            return 1

    if chrome_running():
        print("Quitting Chrome to use your logged-in profile…")
        quit_chrome()

    if not CHROME_USER_DATA.is_dir():
        print("Chrome profile not found")
        return 1

    ok_all = True
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            str(CHROME_USER_DATA),
            channel="chrome",
            headless=False,
            locale="ja-JP",
            args=["--profile-directory=Default", "--disable-blink-features=AutomationControlled"],
            viewport={"width": 1440, "height": 900},
        )
        page = context.pages[0] if context.pages else context.new_page()
        for note_id, img in JOBS:
            if not upload_one(page, note_id, img):
                ok_all = False
                page.screenshot(path=str(Path(__file__).resolve().parents[1] / f".prototype/note-upload-fail-{note_id}.png"))
        context.close()

    subprocess.run(["open", "-a", "Google Chrome"], check=False)
    return 0 if ok_all else 2


if __name__ == "__main__":
    sys.exit(main())