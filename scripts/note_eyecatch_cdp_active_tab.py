#!/usr/bin/env python3
"""Upload eyecatch to the already-open note editor tab via Chrome CDP :9223 (no goto loop)."""

from __future__ import annotations

import sys
from pathlib import Path

CDP = "http://127.0.0.1:9223"


def set_eyecatch(page, img: Path) -> bool:
    page.wait_for_timeout(800)
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(300)
    page.locator('[aria-label="画像を追加"]').click(timeout=5000)
    page.wait_for_timeout(500)
    upl = page.get_by_role("menuitem", name="画像をアップロード")
    if not upl.count():
        upl = page.get_by_text("画像をアップロード").first
    with page.expect_file_chooser(timeout=20_000) as fc:
        upl.click(timeout=5000)
    fc.value.set_files(str(img))
    page.wait_for_timeout(4000)
    if page.get_by_role("button", name="保存").is_visible(timeout=3000):
        page.get_by_role("button", name="保存").click()
        page.wait_for_timeout(2500)
    return True


def save(page) -> None:
    for name in ("下書き保存", "一時保存", "更新する", "保存"):
        try:
            b = page.get_by_role("button", name=name).first
            if b.is_visible(timeout=2000) and b.is_enabled():
                b.click()
                page.wait_for_timeout(3000)
                return
        except Exception:
            continue


def main() -> int:
    note_sub = sys.argv[1] if len(sys.argv) > 1 else "n76d6ce2f2f01"
    img = Path(
        sys.argv[2]
        if len(sys.argv) > 2
        else Path.home() / "Desktop" / "note-echo-tonari-eyecatch-ep3-evals-1280x670.png"
    )
    if not img.is_file():
        print("missing", img)
        return 1
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp(CDP)
        page = None
        for ctx in browser.contexts:
            for tab in ctx.pages:
                if note_sub in tab.url and "editor.note.com" in tab.url:
                    page = tab
                    break
            if page:
                break
        if not page:
            print("editor tab not found on CDP", note_sub)
            return 2
        page.bring_to_front()
        ok = set_eyecatch(page, img)
        if not ok:
            print("upload failed")
            return 3
        save(page)
        print("eyecatch set + draft saved on", page.url)
    return 0


if __name__ == "__main__":
    sys.exit(main())