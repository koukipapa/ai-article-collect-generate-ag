#!/usr/bin/env python3
"""Connect to Chrome on :9223 and upload eyecatches (profile: ~/.chrome-note-eyecatch)."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

CDP = "http://127.0.0.1:9223"
DESKTOP = Path.home() / "Desktop"
JOBS = [
    ("nfc7c5787223b", DESKTOP / "note-echo-tonari-eyecatch-1280x670.png"),
    ("nb20fcbcf83ad", DESKTOP / "note-echo-tonari-eyecatch-ep2-qubot-1280x670.png"),
]
PROTOTYPE = Path(__file__).resolve().parents[1] / ".prototype"


def editor_ready(page) -> bool:
    if page.locator("h1").filter(has_text="ログイン").count():
        return False
    if page.get_by_role("button", name="ログイン").is_visible(timeout=500):
        return False
    if page.locator('[contenteditable="true"]').count() >= 1:
        return True
    if page.get_by_role("button", name="公開設定").count():
        return True
    if page.get_by_text("アイキャッチ", exact=False).count():
        return True
    return False


def wait_logged_in(page, note_id: str, timeout_s: int = 240) -> bool:
    url = f"https://editor.note.com/notes/{note_id}/edit/"
    page.goto(url, wait_until="domcontentloaded", timeout=120_000)
    t0 = time.time()
    alerted = False
    while time.time() - t0 < timeout_s:
        if editor_ready(page):
            return True
        if not alerted:
            subprocess.run(
                [
                    "osascript",
                    "-e",
                    'display alert "note アイキャッチ自動設定" message "いま開いている Chrome（自動起動）で note にログインしてください。ログイン後、自動で画像を貼ります（最大4分）。" as informational',
                ],
                check=False,
            )
            alerted = True
        if "mfa" in page.url:
            subprocess.run(
                [
                    "osascript",
                    "-e",
                    'display alert "note 2段階認証" message "開いている Chrome で認証を完了してください" as informational',
                ],
                check=False,
            )
        elif "login" in page.url:
            subprocess.run(
                [
                    "osascript",
                    "-e",
                    'display alert "note ログイン" message "開いている Chrome（ポート9223）で Google ログインしてください" as informational',
                ],
                check=False,
            )
        time.sleep(2)
        page.goto(url, wait_until="domcontentloaded", timeout=120_000)
    return False


def set_eyecatch(page, img: Path) -> bool:
    page.wait_for_timeout(2500)
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(500)

    # 記事設定 → アイキャッチ（サイドパネル）
    for menu in ("記事設定", "設定", "その他"):
        try:
            b = page.get_by_role("button", name=menu).first
            if b.is_visible(timeout=1500):
                b.click()
                page.wait_for_timeout(800)
        except Exception:
            pass

    triggers = [
        "アイキャッチ画像を設定",
        "アイキャッチ画像",
        "アイキャッチ",
        "見出し画像",
        "画像を選択",
        "画像をアップロード",
        "カバー画像",
    ]
    for t in triggers:
        try:
            el = page.get_by_text(t, exact=False).first
            if el.is_visible(timeout=1200):
                el.click(timeout=4000)
                page.wait_for_timeout(1000)
                break
        except Exception:
            pass

    for i in range(page.locator('input[type="file"]').count()):
        try:
            page.locator('input[type="file"]').nth(i).set_input_files(str(img), timeout=12_000)
            page.wait_for_timeout(4000)
            return True
        except Exception:
            continue

    try:
        with page.expect_file_chooser(timeout=6000) as fc_info:
            page.locator("button").filter(has_text="画像").first.click(timeout=3000)
        fc_info.value.set_files(str(img))
        page.wait_for_timeout(4000)
        return True
    except Exception:
        pass
    return False


def save(page) -> None:
    for name in ("更新する", "更新", "保存する", "保存"):
        try:
            b = page.get_by_role("button", name=name).first
            if b.is_visible(timeout=2500) and b.is_enabled():
                b.click()
                page.wait_for_timeout(5000)
                return
        except Exception:
            continue


def main() -> int:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        context = browser.contexts[0] if browser.contexts else browser.new_context()
        page = context.pages[0] if context.pages else context.new_page()
        page.bring_to_front()

        all_ok = True
        for note_id, img in JOBS:
            if not img.is_file():
                print("missing", img)
                return 1
            print("note", note_id)
            if not wait_logged_in(page, note_id):
                print("login timeout", note_id)
                all_ok = False
                continue
            ok = set_eyecatch(page, img)
            if not ok:
                page.screenshot(path=str(PROTOTYPE / f"eyecatch-fail-{note_id}.png"), full_page=True)
                print("upload fail", note_id)
                all_ok = False
            else:
                save(page)
                print("saved", note_id)

        browser.close()
    return 0 if all_ok else 2


if __name__ == "__main__":
    sys.exit(main())