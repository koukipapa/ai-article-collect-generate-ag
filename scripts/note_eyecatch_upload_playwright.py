#!/usr/bin/env python3
"""Upload note eyecatch images via Playwright (headed). Reuses profile in ~/.note-playwright-profile."""

from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILE = Path.home() / ".note-playwright-profile"
DESKTOP = Path.home() / "Desktop"

UPLOADS = [
    ("nfc7c5787223b", DESKTOP / "note-echo-tonari-eyecatch-1280x670.png"),
    ("nb20fcbcf83ad", DESKTOP / "note-echo-tonari-eyecatch-ep2-qubot-1280x670.png"),
]


def main() -> int:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Run: .venv/bin/pip install playwright && .venv/bin/playwright install chromium")
        return 1

    for _nid, img in UPLOADS:
        if not img.is_file():
            print(f"Missing: {img}")
            return 1

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            str(PROFILE),
            headless=False,
            viewport={"width": 1440, "height": 900},
            locale="ja-JP",
            args=["--disable-blink-features=AutomationControlled"],
        )
        page = context.pages[0] if context.pages else context.new_page()

        for note_id, img_path in UPLOADS:
            url = f"https://note.com/notes/{note_id}/edit"
            print(f"==> {url}")
            page.goto(url, wait_until="domcontentloaded", timeout=120_000)
            deadline = time.time() + 300
            while "login" in page.url or "mfa" in page.url:
                if time.time() > deadline:
                    print("Timeout: log in to note in the opened browser window, then re-run this script.")
                    context.close()
                    return 2
                print("Waiting for login (complete sign-in in the browser window)...")
                time.sleep(3)
                page.goto(url, wait_until="domcontentloaded", timeout=120_000)

            page.wait_for_timeout(2000)
            # Eyecatch area: click placeholder then set file on hidden input
            clicked = False
            for label in (
                "アイキャッチ",
                "見出し画像",
                "カバー",
                "画像を追加",
                "画像を選択",
                " eyecatch ",
            ):
                try:
                    loc = page.get_by_text(label, exact=False).first
                    if loc.is_visible(timeout=1500):
                        loc.click(timeout=3000)
                        clicked = True
                        break
                except Exception:
                    pass

            if not clicked:
                try:
                    page.locator('[class*="eyecatch"], [class*="Eyecatch"], [data-testid*="eyecatch"]').first.click(
                        timeout=3000
                    )
                    clicked = True
                except Exception:
                    pass

            file_set = False
            inputs = page.locator('input[type="file"]')
            for i in range(inputs.count()):
                inp = inputs.nth(i)
                try:
                    inp.set_input_files(str(img_path), timeout=10_000)
                    file_set = True
                    print(f"Uploaded {img_path.name}")
                    break
                except Exception:
                    continue

            if not file_set:
                print("Could not find file input — set eyecatch manually in the open browser, then press Enter here.")
                input()

            page.wait_for_timeout(2500)

            saved = False
            for name in ("更新する", "更新", "保存する", "保存", "記事を更新", "変更を保存"):
                try:
                    btn = page.get_by_role("button", name=name).first
                    if btn.is_visible(timeout=2000) and btn.is_enabled():
                        btn.click()
                        saved = True
                        print(f"Clicked: {name}")
                        break
                except Exception:
                    continue

            if not saved:
                print("Save button not found — click 更新 manually in the browser, then press Enter.")
                input()

            page.wait_for_timeout(3000)

        print("Done both articles.")
        context.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())