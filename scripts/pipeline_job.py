"""Pipeline job state for UI polling."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
JOB_PATH = ROOT / ".prototype" / "pipeline-job.json"


def write_job(payload: dict[str, Any]) -> None:
    JOB_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload.setdefault("updated_at", datetime.now(timezone.utc).isoformat())
    JOB_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def read_job() -> dict[str, Any] | None:
    if not JOB_PATH.is_file():
        return None
    try:
        return json.loads(JOB_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None