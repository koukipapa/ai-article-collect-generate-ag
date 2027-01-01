"""Pipeline job state for UI polling."""

from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
JOB_PATH = ROOT / ".prototype" / "pipeline-job.json"


def write_job(payload: dict[str, Any]) -> None:
    JOB_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload.setdefault("updated_at", datetime.now(timezone.utc).isoformat())
    JOB_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _pipeline_process_lines() -> list[str]:
    try:
        out = subprocess.check_output(
            ["pgrep", "-fl", "run_daily_pipeline.py"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        return [ln for ln in out.strip().splitlines() if ln.strip()]
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []


def pipeline_process_alive(job: dict[str, Any]) -> bool:
    pid = job.get("pid")
    if pid is not None:
        try:
            os.kill(int(pid), 0)
            return True
        except (OSError, ValueError, TypeError):
            pass
    date_str = job.get("date")
    lines = _pipeline_process_lines()
    if not lines:
        return False
    if not date_str:
        return True
    return any(str(date_str) in ln for ln in lines)


def reconcile_job(job: dict[str, Any] | None, *, persist: bool = True) -> dict[str, Any] | None:
    """If JSON says running but no host process, mark interrupted (server restart / crash)."""
    if not job or job.get("state") != "running":
        return job
    if pipeline_process_alive(job):
        return job
    phase = job.get("phase") or "?"
    updated: dict[str, Any] = {
        **job,
        "state": "interrupted",
        "previous_state": "running",
        "interrupted_at": datetime.now(timezone.utc).isoformat(),
        "error": (
            "パイプラインのプロセスが見つかりません（サーバー再起動や異常終了の可能性があります）。"
            f" 最後の段階: {phase}。もう一度「一気通貫」を実行してください。"
        ),
    }
    if persist:
        write_job(updated)
        try:
            from ui_session import read_session, write_session

            session = read_session()
            if session.get("date") == job.get("date"):
                msg = str(session.get("message") or "")
                if "実行中" in msg:
                    write_session(
                        {
                            **session,
                            "message": (
                                "前回の一気通貫は途中で止まりました。"
                                f"（{phase}）再実行してください。"
                            ),
                        }
                    )
        except ImportError:
            pass
    return updated


def read_job() -> dict[str, Any] | None:
    if not JOB_PATH.is_file():
        return None
    try:
        job = json.loads(JOB_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None
    return reconcile_job(job)