#!/usr/bin/env python3
"""Prefer project .venv Python for pipeline subprocesses (playwright, cursor-sdk)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def preferred_python() -> str:
    v = ROOT / ".venv" / "bin" / "python3"
    if v.is_file():
        return str(v)
    return sys.executable