#!/usr/bin/env python3
"""Step ⑱: run note_draft_push.py locally (no Cursor Agent — Playwright needs real browser)."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from env_loader import load_dotenv  # noqa: E402
from note_gate_status import parse_draft_upload_report  # noqa: E402
from runtime_python import preferred_python  # noqa: E402

PY = preferred_python()


def upload_verdict_ok(report: Path) -> bool:
    parsed = parse_draft_upload_report(report)
    if (parsed.get("verdict") or "").upper() != "PASS":
        return False
    return bool(parsed.get("edit_url") or parsed.get("note_id"))


def run_script(date_str: str) -> int:
    proc = subprocess.run(
        [PY, str(ROOT / "scripts" / "note_draft_push.py"), "--date", date_str],
        cwd=ROOT,
    )
    return proc.returncode


def run(date_str: str) -> tuple[int, str]:
    """Run ⑱ locally only — Playwright must not run inside Cursor Agent (sandbox / profile lock)."""
    load_dotenv()
    report = ROOT / f"drafts/{date_str}-note-draft-upload.md"
    code = run_script(date_str)
    if code == 0 and upload_verdict_ok(report):
        return 0, f"⑱ PASS — see {report.name}"

    hint = (
        "⑱ はブラウザ自動化のため **この Mac 上の Python からのみ** 実行してください。\n"
        f"  {PY} scripts/note_draft_push.py --date {date_str}\n"
        "または UI の「⑱ 下書きを note に再送」。\n"
        "Chrome が「既存のセッション」と出たら note 用プロファイルを使う Chrome を閉じてから再実行。\n"
        "予備: note-free-draft を「全文コピー」で note に手動貼り付け。"
    )
    if code == 2:
        return 2, "note ログイン待ち — ブラウザでログイン後、上記コマンドまたは UI 再送。\n" + hint
    tail = report.read_text(encoding="utf-8")[-1200:] if report.is_file() else ""
    return code or 1, hint + ("\n\n--- note-draft-upload.md ---\n" + tail if tail else "")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    args = p.parse_args()
    code, msg = run(args.date)
    print(msg)
    raise SystemExit(code)


if __name__ == "__main__":
    main()