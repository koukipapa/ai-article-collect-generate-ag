#!/usr/bin/env python3
"""Upload one eyecatch to a note editor (Playwright persistent profile)."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILE = Path.home() / ".note-playwright-profile"


def set_eyecatch(page, img: Path) -> bool:
    page.wait_for_timeout(2500)
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(500)
    for menu in ("記事設定", "設定", "その他"):
        try:
            b = page.get_by_role("button", name=menu).first
            if b.is_visible(timeout=1500):
                b.click()
                page.wait_for_timeout(800)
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
        return False


def save(page) -> None:
    for name in ("一時保存", "更新する", "更新", "保存する", "保存"):
        try:
            b = page.get_by_role("button", name=name).first
            if b.is_visible(timeout=2500) and b.is_enabled():
                b.click()
                page.wait_for_timeout(5000)
                return
        except Exception:
            continue


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--note-id", required=True)
    p.add_argument("--image", type=Path, required=True)
    p.add_argument("--login-wait", type=int, default=300)
    args = p.parse_args()
    if not args.image.is_file():
        print("missing image", args.image)
        return 1

    from playwright.sync_api import sync_playwright

    url = f"https://editor.note.com/notes/{args.note_id}/edit/"
    with sync_playwright() as pw:
        context = pw.chromium.launch_persistent_context(
            str(PROFILE),
            headless=False,
            viewport={"width": 1440, "height": 900},
            locale="ja-JP",
        )
        page = context.pages[0] if context.pages else context.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=120_000)
        deadline = time.time() + args.login_wait
        while time.time() < deadline:
            if page.locator('[contenteditable="true"]').count() >= 1:
                break
            if page.get_by_role("button", name="公開設定").count():
                break
            if "login" not in page.url and "mfa" not in page.url:
                if page.get_by_text("アイキャッチ", exact=False).count():
                    break
            time.sleep(2)
            # 既に開いている編集タブを壊さない — login 待ち中に goto しない
        else:
            print("login timeout — log in via opened browser and re-run")
            context.close()
            return 2
        ok = set_eyecatch(page, args.image)
        if not ok:
            shot = ROOT / ".prototype" / f"eyecatch-fail-{args.note_id}.png"
            shot.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(shot), full_page=True)
            print("upload fail, screenshot", shot)
            context.close()
            return 3
        save(page)
        print("saved eyecatch for", args.note_id)
        context.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())