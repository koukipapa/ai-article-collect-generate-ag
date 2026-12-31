"""UI session: fresh dashboard until the user runs end-to-end (not stale files on disk)."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SESSION_PATH = ROOT / ".prototype" / "ui-session.json"


def read_session() -> dict[str, Any]:
    if not SESSION_PATH.is_file():
        return {}
    try:
        return json.loads(SESSION_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def write_session(payload: dict[str, Any]) -> dict[str, Any]:
    SESSION_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload["updated_at"] = datetime.now(timezone.utc).isoformat()
    SESSION_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def reset_for_date(date_str: str, *, archive: bool = False) -> dict[str, Any]:
    """Dashboard 未着手。既定では当日成果物を drafts/_archive へ退避（誤解防止）。"""
    archive_info: dict[str, Any] = {"archived": False, "count": 0}
    if archive:
        try:
            from archive_run_artifacts import archive_for_date

            archive_info = archive_for_date(date_str)
        except Exception as exc:  # noqa: BLE001
            archive_info = {"archived": False, "error": str(exc)}

    job_path = ROOT / ".prototype" / "pipeline-job.json"
    if job_path.is_file():
        try:
            job = json.loads(job_path.read_text(encoding="utf-8"))
            if job.get("state") == "running":
                return read_session()
        except json.JSONDecodeError:
            pass
        job_path.write_text(
            json.dumps({"state": "idle", "date": date_str}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    if archive_info.get("archived"):
        msg = (
            f"リセット済み。前回の成果物 {archive_info.get('count', 0)} 件を "
            f"{archive_info.get('archive_dir', 'drafts/_archive')} に退避しました。"
            " 一気通貫で今回分を新規生成してください。"
        )
    elif archive_info.get("error"):
        msg = f"リセット済み（退避エラー: {archive_info['error']}）。一気通貫で開始してください。"
    else:
        msg = "リセット済み。一気通貫で今回の調査・生成を開始してください。"
    return write_session(
        {
            "date": date_str,
            "awaiting_run": True,
            "run_started_at": None,
            "archive": archive_info,
            "message": msg,
        }
    )


def mark_run_started(date_str: str) -> dict[str, Any]:
    return write_session(
        {
            "date": date_str,
            "awaiting_run": False,
            "run_started_at": time.time(),
            "message": "一気通貫実行中…",
        }
    )


def step_file_complete(path: Path, session: dict[str, Any]) -> bool:
    if not path.is_file():
        return False
    if session.get("awaiting_run"):
        return False
    started = session.get("run_started_at")
    if started is None:
        return False
    return path.stat().st_mtime >= float(started) - 2.0


PIPELINE_PHASE_ORDER: list[str] = [
    "init",
    "scrape_collect.py",
    "collect.py",
    "trust_rate.py",
    "third_party_context.py",
    "applied_topic_picker.py",
    "cursor_orchestrate.py",
    "quality_panel_lint.py",
    "cursor_applied_orchestrate.py",
    "note_publish_assets.py",
    "note_url_lint.py",
    "note_fc_evidence.py",
    "cursor_note_orchestrate.py",
    "note_fact_phrase_lint.py",
    "complete",
]


def phase_at_least(current: str, minimum: str) -> bool:
    if not current:
        return False
    order = PIPELINE_PHASE_ORDER
    try:
        return order.index(current) >= order.index(minimum)
    except ValueError:
        return False


def min_phase_for_step(step_id: int) -> str:
    if step_id == 1:
        return "trust_rate.py"
    if step_id == 2:
        return "third_party_context.py"
    if step_id == 12:
        return "third_party_context.py"
    if 3 <= step_id <= 10:
        return "quality_panel_lint.py"
    if step_id == 11:
        return "cursor_applied_orchestrate.py"
    if step_id == 13:
        return "cursor_note_orchestrate.py"
    if step_id in (14, 141):
        return "note_fact_phrase_lint.py"
    if step_id in (15, 16):
        return "complete"
    return "complete"


def step_complete_for_running_job(step_id: int, phase: str, path: Path, session: dict[str, Any]) -> bool:
    """During an active run, do not show step done until execution has passed that point."""
    if not phase_at_least(phase, min_phase_for_step(step_id)):
        return False
    return step_file_complete(path, session)