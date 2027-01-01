#!/usr/bin/env python3
"""Full daily pipeline: scripts 1–2–12, Cursor SDK 3–10, structural quality 11."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from env_loader import load_dotenv  # noqa: E402
from pipeline_gates import (  # noqa: E402
    applied_articles_ready,
    applied_signoff_ok,
    article_gates_ok,
    note_gates_ok,
)
from pipeline_job import write_job  # noqa: E402
from runtime_python import preferred_python  # noqa: E402
from ui_session import mark_run_started  # noqa: E402

PY = preferred_python()


def step(script: str, date: str, job: dict) -> int:
    job["phase"] = script
    write_job(job)
    proc = subprocess.run(
        [PY, str(ROOT / "scripts" / script), "--date", date],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    job["log"] = (job.get("log") or "") + f"\n=== {script} ===\n{proc.stdout}{proc.stderr}"
    write_job(job)
    return proc.returncode


def main() -> None:
    load_dotenv()
    p = argparse.ArgumentParser(description="Run full daily article pipeline")
    p.add_argument("--date", required=True)
    p.add_argument("--skip-cursor", action="store_true", help="Only run script steps 1-2, 11-12")
    p.add_argument("--quality-panel-agent", action="store_true", help="Ask Cursor agent for full 5-view panel")
    p.add_argument(
        "--use-scrape",
        action="store_true",
        help="Step1: scrape_collect.py (HP/GitHub/Zenn/note) + applied_topic_picker after trust",
    )
    p.add_argument(
        "--with-note",
        action="store_true",
        help="After article pipeline: ⑬ script + Cursor ⑭–⑯ until PASS（note 投稿は UI の全文コピー）",
    )
    p.add_argument(
        "--skip-note-upload",
        action="store_true",
        help="With --with-note: skip ⑱ note.com draft + eyecatch (local md only)",
    )
    p.add_argument(
        "--with-applied",
        action="store_true",
        help="After trend article: Cursor S3–S4 applied articles until PASS",
    )
    args = p.parse_args()
    date = args.date

    e2e = args.use_scrape and (args.with_note or args.with_applied)
    if e2e:
        mark_run_started(date)

    job = {
        "date": date,
        "state": "running",
        "phase": "init",
        "log": "",
        "pid": os.getpid(),
        "auto_cursor": not args.skip_cursor,
        "mode": "end-to-end" if e2e else ("full-refresh" if args.use_scrape else "pipeline"),
        "with_applied": args.with_applied,
        "with_note": args.with_note,
    }
    write_job(job)

    collector = "scrape_collect.py" if args.use_scrape else "collect.py"
    for script in (collector, "trust_rate.py", "third_party_context.py"):
        code = step(script, date, job)
        if code != 0:
            job["state"] = "failed"
            job["error"] = f"{script} exit {code}"
            write_job(job)
            sys.exit(code)
    if args.use_scrape:
        code = step("applied_topic_picker.py", date, job)
        if code != 0:
            job["state"] = "failed"
            job["error"] = f"applied_topic_picker.py exit {code}"
            write_job(job)
            sys.exit(code)

    if not args.skip_cursor:
        job["phase"] = "cursor_orchestrate.py"
        write_job(job)
        cmd = [PY, str(ROOT / "scripts" / "cursor_orchestrate.py"), "--date", date]
        if args.quality_panel_agent:
            cmd.append("--quality-panel")
        if args.use_scrape:
            cmd.append("--refresh")
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        job["log"] += f"\n=== cursor_orchestrate ===\n{proc.stdout}{proc.stderr}"
        if proc.returncode == 3:
            job["state"] = "needs_api_key"
            job["error"] = proc.stdout or proc.stderr
            write_job(job)
            print(job["error"])
            sys.exit(3)
        if proc.returncode == 4:
            job["state"] = "needs_sdk"
            write_job(job)
            sys.exit(4)
        if proc.returncode != 0:
            job["state"] = "failed"
            job["error"] = "cursor_orchestrate failed"
            write_job(job)
            sys.exit(proc.returncode)

    # Structural quality (runs even if readable missing — will fail softly)
    code = step("quality_panel_lint.py", date, job)
    if code != 0 and (ROOT / "drafts" / f"{date}-readable.md").is_file():
        job["quality_warn"] = "structural score below 70"

    if args.with_applied:
        ok, errs = article_gates_ok(date)
        if not ok:
            job["state"] = "failed"
            job["error"] = "応用層の前に動向ゲート未達: " + ", ".join(errs)
            write_job(job)
            sys.exit(2)

        def run_applied_cursor(revision: bool) -> int:
            job["phase"] = "cursor_applied_orchestrate.py"
            write_job(job)
            cmd = [PY, str(ROOT / "scripts" / "cursor_applied_orchestrate.py"), "--date", date]
            if revision:
                cmd.append("--revision")
            proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            job["log"] += f"\n=== cursor_applied_orchestrate ===\n{proc.stdout}{proc.stderr}"
            write_job(job)
            return proc.returncode

        acode = run_applied_cursor(False)
        if acode == 3:
            job["state"] = "needs_api_key"
            job["error"] = "CURSOR_API_KEY 未設定（応用記事）"
            write_job(job)
            sys.exit(3)
        if acode == 4:
            job["state"] = "needs_sdk"
            write_job(job)
            sys.exit(4)
        if not applied_signoff_ok(date) or not applied_articles_ready(date):
            run_applied_cursor(True)
            if not applied_signoff_ok(date) or not applied_articles_ready(date):
                job["state"] = "failed"
                job["error"] = "応用記事ゲート未達（applied-signoff または実稿不足）"
                write_job(job)
                sys.exit(2)
        job["applied_ready"] = True

    if args.with_note:
        ok, errs = article_gates_ok(date)
        if not ok:
            job["state"] = "failed"
            job["error"] = "note 前に記事ゲート未達: " + ", ".join(errs)
            write_job(job)
            sys.exit(2)

        code = step("note_publish_assets.py", date, job)
        if code != 0:
            job["state"] = "failed"
            job["error"] = f"note_publish_assets.py exit {code}"
            write_job(job)
            sys.exit(code)

        for script in ("note_url_lint.py", "note_fc_evidence.py"):
            step(script, date, job)

        def run_note_cursor(revision: bool) -> int:
            job["phase"] = "cursor_note_orchestrate.py"
            write_job(job)
            cmd = [PY, str(ROOT / "scripts" / "cursor_note_orchestrate.py"), "--date", date]
            if revision:
                cmd.append("--revision")
            proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            job["log"] += f"\n=== cursor_note_orchestrate ===\n{proc.stdout}{proc.stderr}"
            write_job(job)
            return proc.returncode

        ncode = run_note_cursor(False)
        if ncode == 3:
            job["state"] = "needs_api_key"
            job["error"] = "CURSOR_API_KEY 未設定（note ⑭–⑯）"
            write_job(job)
            sys.exit(3)
        if ncode == 4:
            job["state"] = "needs_sdk"
            write_job(job)
            sys.exit(4)

        ok, errs = note_gates_ok(date)
        if not ok:
            run_note_cursor(True)

        for script in (
            "note_desk_polish.py",
            "note_desk_lint.py",
            "note_fact_phrase_lint.py",
            "note_x_post.py",
        ):
            code = step(script, date, job)
            if code != 0 and script != "note_x_post.py":
                job["state"] = "failed"
                job["error"] = f"{script} exit {code}（デスク仕上げ後に ⑭ 差し戻し可）"
                write_job(job)
                sys.exit(code)

        ok, errs = note_gates_ok(date)
        if not ok:
            job["state"] = "failed"
            job["error"] = "note ゲート未達: " + ", ".join(errs)
            write_job(job)
            sys.exit(2)

        job["note_ready"] = True

        if not args.skip_note_upload:
            job["phase"] = "cursor_note_draft_orchestrate.py"
            write_job(job)
            proc = subprocess.run(
                [PY, str(ROOT / "scripts" / "cursor_note_draft_orchestrate.py"), "--date", date],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            job["log"] += f"\n=== cursor_note_draft_orchestrate ===\n{proc.stdout}{proc.stderr}"
            write_job(job)
            from note_gate_status import parse_draft_upload_report  # noqa: E402

            upload_report = ROOT / "drafts" / f"{date}-note-draft-upload.md"
            up = parse_draft_upload_report(upload_report)
            upload_pass = (up.get("verdict") or "").upper() == "PASS" and bool(
                up.get("edit_url") or up.get("note_id")
            )
            if proc.returncode == 2 or not upload_pass:
                err_tail = (proc.stdout or "") + (proc.stderr or "")
                if proc.returncode == 2 or "ログイン" in err_tail or "プロファイル" in err_tail:
                    job["state"] = "needs_note_login"
                    job["error"] = (
                        err_tail[-2000:].strip()
                        or "note ログイン待ち: ブラウザで note.com にサインイン後、"
                        f"{PY} scripts/note_draft_push.py --date {date}"
                    )
                    write_job(job)
                    sys.exit(2)
                if proc.returncode == 4 or "playwright 未インストール" in err_tail:
                    job["state"] = "needs_playwright"
                    job["error"] = (
                        f"{PY} -m pip install playwright && {PY} -m playwright install chromium"
                    )
                    write_job(job)
                    sys.exit(4)
                job["state"] = "needs_note_draft"
                job["error"] = (
                    "⑱ 未 PASS — UI「⑱ 下書きを note に再送」または "
                    f"{PY} scripts/note_draft_push.py --date {date}"
                )
                write_job(job)
                sys.exit(2)
            job["note_draft_uploaded"] = True

    job["state"] = "done"
    job["phase"] = "complete"
    if e2e:
        import time

        from ui_session import write_session

        run_ts = read_session_run_ts()
        if run_ts is None:
            run_ts = time.time() - 30
        write_session(
            {
                "date": date,
                "awaiting_run": False,
                "run_started_at": run_ts,
                "message": "一気通貫完了。成果物は今回の実行分として表示されます。",
            }
        )
    write_job(job)
    print(f"Pipeline finished for {date} state={job['state']}")
    sys.exit(0)


def read_session_run_ts():
    from ui_session import read_session

    s = read_session()
    return s.get("run_started_at")


if __name__ == "__main__":
    main()