#!/usr/bin/env python3
"""Local dashboard for pipeline status and RSS collect trigger."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
PROTOTYPE = Path(__file__).resolve().parent
RUNTIME_DIR = ROOT / ".prototype"
PORT = int(os.environ.get("PORT", "8765"))

sys.path.insert(0, str(ROOT / "scripts"))
try:
    from env_loader import load_dotenv as _load_dotenv
    from runtime_python import preferred_python as _preferred_python

    _load_dotenv()
except ImportError:
    _preferred_python = lambda: sys.executable  # type: ignore[assignment,misc]


def write_runtime(bound_port: int) -> None:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "port": bound_port,
        "pid": os.getpid(),
        "url": f"http://127.0.0.1:{bound_port}/",
    }
    (RUNTIME_DIR / "runtime.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

STEPS = [
    {"id": 1, "agent": "news-collector", "label": "収集", "paths": ["data/raw/{d}/sources.json"]},
    {"id": 2, "agent": "source-trust-rater", "label": "信頼判定", "paths": ["data/raw/{d}/sources-trusted.json"]},
    {"id": 3, "agent": "trend-context-analyst", "label": "動向文脈", "paths": ["drafts/{d}-trend-context.md"]},
    {"id": 4, "agent": "trend-article-writer", "label": "英語骨子", "paths": ["drafts/{d}-trend-draft.md"]},
    {"id": 5, "agent": "en-ja-translator", "label": "日本語訳", "paths": ["drafts/{d}-trend-ja-draft.md"]},
    {"id": 6, "agent": "ai-tech-specialist", "label": "技術レビュー", "paths": ["drafts/{d}-translation-tech-review.md"]},
    {"id": 7, "agent": "translation-reviewer", "label": "翻訳責任", "paths": ["drafts/{d}-translation-signoff.md"]},
    {"id": 8, "agent": "plain-language-editor", "label": "平易化", "paths": ["drafts/{d}-readable.md"]},
    {"id": 9, "agent": "editor-in-chief", "label": "編集整合", "paths": ["drafts/{d}-editorial-integrity.md"]},
    {"id": 10, "agent": "auditor", "label": "最終監査", "paths": ["audits/{d}-report.md"]},
    {"id": 11, "agent": "quality-panel-reviewer", "label": "品質査読", "paths": ["drafts/{d}-quality-panel.md"]},
    {"id": 12, "agent": "third-party-evidence-finder", "label": "二次文脈", "paths": ["data/raw/{d}/third-party-context.md"]},
]

NOTE_STEPS = [
    {
        "id": 13,
        "agent": "note-publish-planner",
        "label": "note資産（⑬・スクリプト）",
        "paths": ["drafts/{d}-note-series.md", "drafts/{d}-note-free-outline.md"],
    },
    {
        "id": 14,
        "agent": "note-article-editor",
        "label": "無料稿（⑭）",
        "paths": ["drafts/{d}-note-free-draft.md"],
    },
    {
        "id": 141,
        "agent": "note-paid-article-editor",
        "label": "有料稿（⑭b）",
        "paths": ["drafts/{d}-note-paid-draft.md"],
    },
    {
        "id": 15,
        "agent": "note-readability-checker",
        "label": "読みやすさ（⑮）",
        "paths": ["drafts/{d}-note-readability-review.md"],
    },
    {
        "id": 16,
        "agent": "note-pre-publish-fact-checker",
        "label": "公開前ファクト（⑯）",
        "paths": ["drafts/{d}-note-pre-publish-checklist.md"],
    },
    {
        "id": 162,
        "agent": "note-sales-quality-reviewer",
        "label": "販売品質（⑯′参考）",
        "paths": ["drafts/{d}-note-sales-quality.md"],
    },
    {
        "id": 17,
        "agent": "note-improvement-analyst",
        "label": "公開後改善（⑰）",
        "paths": ["drafts/{d}-note-improvement-report.md"],
    },
]

UI_VERSION = 51

try:
    from pipeline_job import read_job as _read_job
except ImportError:
    _read_job = lambda: None

try:
    from quality_review_report import build_report as _quality_report
except ImportError:
    _quality_report = None

try:
    from note_publish_assets import _gates_ok as _note_gates_ok
    from note_publish_assets import run as _note_publish_run
except ImportError:
    _note_gates_ok = None
    _note_publish_run = None

try:
    from note_gate_status import build_note_gate as _build_note_gate
    from note_gate_status import enrich_note_steps as _enrich_note_steps
except ImportError:
    _build_note_gate = None
    _enrich_note_steps = None

try:
    from note_x_post import generate as _generate_x_post
    from note_x_post import x_post_path as _x_post_path
except ImportError:
    _generate_x_post = None
    _x_post_path = None

try:
    from ui_session import read_session as _read_ui_session
    from ui_session import reset_for_date as _reset_ui_session
    from ui_session import step_complete_for_running_job as _step_complete_running
    from ui_session import step_file_complete as _step_file_complete
except ImportError:
    _read_ui_session = lambda: {}
    _reset_ui_session = lambda d: {}
    _step_file_complete = lambda p, s: p.is_file()
    _step_complete_running = lambda sid, ph, p, s: p.is_file()


def default_date() -> str:
    try:
        import zoneinfo

        return datetime.now(zoneinfo.ZoneInfo("Asia/Tokyo")).strftime("%Y-%m-%d")
    except Exception:
        return datetime.now().strftime("%Y-%m-%d")


def latest_readable_date() -> str | None:
    drafts = ROOT / "drafts"
    if not drafts.is_dir():
        return None
    best: str | None = None
    for p in drafts.glob("*-readable.md"):
        stem = p.name.removesuffix("-readable.md")
        if len(stem) == 10 and stem[4] == "-" and stem[7] == "-":
            if best is None or stem > best:
                best = stem
    return best


def _session_for_date(date_str: str) -> dict:
    session = _read_ui_session()
    if session.get("date") != date_str:
        return {"date": date_str, "awaiting_run": True, "run_started_at": None}
    return session


def _steps_status(
    step_defs: list,
    date_str: str,
    session: dict | None = None,
    job: dict | None = None,
) -> tuple[list, int]:
    if session is None:
        session = _session_for_date(date_str)
    run_phase = job.get("phase") if job and job.get("state") == "running" else None
    steps_out = []
    done = 0
    for step in step_defs:
        files = []
        all_ok = True
        sid = step.get("id")
        for pattern in step["paths"]:
            rel = pattern.format(d=date_str)
            p = ROOT / rel
            exists = p.is_file()
            if run_phase and sid is not None:
                counts = _step_complete_running(int(sid), run_phase, p, session) if exists else False
            else:
                counts = _step_file_complete(p, session) if exists else False
            files.append({"path": rel, "exists": exists, "counts_now": counts})
            if not counts:
                all_ok = False
        if all_ok:
            done += 1
        steps_out.append({**step, "files": files, "complete": all_ok})
    return steps_out, done


def _iso_to_jst_label(iso: str | None) -> str | None:
    if not iso:
        return None
    try:
        import zoneinfo

        raw = iso.replace("Z", "+00:00")
        dt = datetime.fromisoformat(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=zoneinfo.ZoneInfo("UTC"))
        return dt.astimezone(zoneinfo.ZoneInfo("Asia/Tokyo")).strftime("%Y-%m-%d %H:%M JST")
    except Exception:
        return None


def _collected_sources_preview(date_str: str) -> dict | None:
    """URLs from sources.json (+ trusted flag if sources-trusted.json exists) for UI fact-check."""
    path = ROOT / "data" / "raw" / date_str / "sources.json"
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None

    trusted_ids: set[str] = set()
    trusted_path = ROOT / "data" / "raw" / date_str / "sources-trusted.json"
    if trusted_path.is_file():
        try:
            tdata = json.loads(trusted_path.read_text(encoding="utf-8"))
            for e in tdata.get("items") or []:
                sid = e.get("id")
                if sid:
                    trusted_ids.add(str(sid))
        except json.JSONDecodeError:
            pass

    items_out: list[dict] = []
    for bucket, default_tier in (
        ("items", "primary"),
        ("context_and_competitor", "context"),
    ):
        for e in data.get(bucket) or []:
            url = (e.get("url") or "").strip()
            if not url:
                continue
            sid = str(e.get("id") or "?")
            items_out.append(
                {
                    "id": sid,
                    "title": ((e.get("title") or "").strip() or "（無題）")[:140],
                    "url": url,
                    "channel": e.get("channel"),
                    "tier": e.get("tier") or default_tier,
                    "trusted": sid in trusted_ids if trusted_ids else None,
                }
            )

    max_show = 120
    return {
        "path": str(path.relative_to(ROOT)),
        "trusted_path": str(trusted_path.relative_to(ROOT)) if trusted_path.is_file() else None,
        "count": len(items_out),
        "channel_counts": data.get("channel_counts") or {},
        "items": items_out[:max_show],
        "truncated": len(items_out) > max_show,
        "collector": data.get("collector") or data.get("source"),
        "fetched_at": data.get("fetched_at"),
        "fetched_at_jst": _iso_to_jst_label(data.get("fetched_at")),
        "data_date": data.get("date"),
    }


def _applied_planned_count(date_str: str) -> int:
    """How many applied drafts were slated this run (≤ max cap), from S2 topics."""
    topics = ROOT / f"drafts/{date_str}-applied-topics.md"
    if topics.is_file():
        n = 0
        for line in topics.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.startswith("|"):
                continue
            if line.startswith("| #") or line.startswith("|---"):
                continue
            cells = [c.strip() for c in line.split("|")]
            if len(cells) > 2 and cells[1].isdigit():
                n += 1
        if n:
            return n
    d = ROOT / "drafts" / date_str / "applied"
    if d.is_dir():
        topic_stubs = list(d.glob("applied-*-topic.md"))
        if topic_stubs:
            return len(topic_stubs)
        drafts = [f for f in d.glob("applied-*.md") if "topic" not in f.name]
        if drafts:
            return len(drafts)
    return 0


def _applied_status(date_str: str, session: dict) -> dict:
    d = ROOT / "drafts" / date_str / "applied"
    max_d = 5
    try:
        import yaml

        cfg = yaml.safe_load((ROOT / "config" / "scrape-targets.yaml").read_text(encoding="utf-8"))
        max_d = int((cfg.get("applied_production") or {}).get("max_applied_drafts_per_day") or 5)
    except Exception:
        pass
    written = 0
    if d.is_dir():
        for f in sorted(d.glob("applied-*.md")):
            text = f.read_text(encoding="utf-8", errors="replace")
            if "writer が執筆" in text:
                continue
            if _step_file_complete(f, session) and len(text.strip()) > 400:
                written += 1
    sign = ROOT / f"drafts/{date_str}-applied-signoff.md"
    sign_pass = sign.is_file() and "Verdict: PASS" in sign.read_text(encoding="utf-8", errors="replace")
    planned = _applied_planned_count(date_str)
    if planned > max_d:
        planned = max_d
    if session.get("awaiting_run"):
        sign_pass = False
        written = 0
        planned = 0
    return {
        "max": max_d,
        "planned": planned,
        "written": written,
        "signoff_pass": sign_pass,
        "ready": sign_pass and planned > 0 and written >= planned,
        "topics_path": f"drafts/{date_str}-applied-topics.md",
    }


def pipeline_status(date_str: str) -> dict:
    session = _session_for_date(date_str)
    job = _read_job() if _read_job else None
    if job and job.get("state") == "running" and job.get("date") == date_str:
        session = {**session, "awaiting_run": False}
    steps_out, done = _steps_status(STEPS, date_str, session, job)
    note_steps_out, note_done = _steps_status(NOTE_STEPS, date_str, session, job)
    applied = _applied_status(date_str, session)
    note_gate = _build_note_gate(date_str) if _build_note_gate else {}
    if _enrich_note_steps:
        note_steps_out, note_done = _enrich_note_steps(note_steps_out, date_str, session)
    publish_ready = False
    signoff = ROOT / f"drafts/{date_str}-translation-signoff.md"
    eic = ROOT / f"drafts/{date_str}-editorial-integrity.md"
    audit = ROOT / f"audits/{date_str}-report.md"
    if signoff.is_file() and eic.is_file() and audit.is_file():
        text = audit.read_text(encoding="utf-8", errors="replace")
        publish_ready = "Verdict: PASS" in eic.read_text(encoding="utf-8", errors="replace") and "Verdict: PASS" in text
    trust_score = None
    if _quality_report:
        try:
            trust_score = _quality_report(date_str, session=session).get("overall_trust_score")
        except Exception:
            pass
    draft_path = _note_draft_path(date_str, "free")
    draft_rel = str(draft_path.relative_to(ROOT))
    paid_outline = ROOT / f"drafts/{date_str}-note-paid-outline.md"
    paid_draft_path = _note_draft_path(date_str, "paid")
    post_ready = bool(note_gate.get("note_publish_ready"))
    free_ms = _manuscript_entry(date_str, "free", "note 無料稿（note.com 貼り付け用）")
    paid_ms = _manuscript_entry(
        date_str,
        "paid",
        "有料第5回: Copilot Skills 実践ガイド（SKILL.md・Evals・プロンプト付き）",
    )
    free_ms["post_ready"] = post_ready
    paid_ms["post_ready"] = paid_draft_path.is_file()
    if paid_draft_path.is_file():
        paid_status = "paid_draft_ready"
        paid_label = "有料本文あり"
    elif paid_outline.is_file():
        paid_status = "outline_only"
        paid_label = "有料は目次のみ（本文未）"
    else:
        paid_status = "none"
        paid_label = "有料企画なし"
    x_post_meta: dict = {"exists": False, "path": None, "chars": 0}
    if _x_post_path:
        xp = _x_post_path(date_str)
        if xp.is_file():
            txt = xp.read_text(encoding="utf-8", errors="replace")
            x_post_meta = {
                "exists": True,
                "path": str(xp.relative_to(ROOT)),
                "chars": len(txt),
            }
    note_manuscript = {
        "free": free_ms,
        "paid": paid_ms,
        "x_post": x_post_meta,
        "path": draft_rel,
        "absolute": str(draft_path.resolve()),
        "exists": draft_path.is_file(),
        "bytes": draft_path.stat().st_size if draft_path.is_file() else 0,
        "post_ready": post_ready,
        "label": free_ms["label"],
        "not_readable": "技術正本は drafts/{d}-readable.md（note 稿とは別）".format(d=date_str),
        "paid_status": paid_status,
        "paid_label": paid_label,
        "paid_outline_path": str(paid_outline.relative_to(ROOT)) if paid_outline.is_file() else None,
    }
    readable_path = ROOT / f"drafts/{date_str}-readable.md"
    note_publish_ready = bool(note_gate.get("note_publish_ready"))
    jst_now = default_date()
    collected_sources = _collected_sources_preview(date_str)
    if session.get("awaiting_run"):
        collected_sources = None
        publish_ready = False
        post_ready = False
        note_publish_ready = False
        done = 0
        note_done = 0
        trust_score = None
        for s in steps_out + note_steps_out:
            s["complete"] = False
            s["review_verdict"] = None
            s["findings"] = []
            s.pop("rollback_to", None)
        note_manuscript["post_ready"] = False
        note_manuscript["exists"] = False
        free_ms["post_ready"] = False
    stale_artifacts = any(
        f.get("exists") and not f.get("counts_now") for s in steps_out + note_steps_out for f in s["files"]
    )
    return {
        "service": "ai-article-ag-prototype",
        "ui_version": UI_VERSION,
        "ui_session": session,
        "ui_stale_artifacts": stale_artifacts,
        "note_track": True,
        "launcher_hint": "デスクトップの AI記事収集生成AG.app がサーバーを起動し、この画面を開きます（単体の別ウィンドウアプリではありません）。",
        "today_jst": jst_now,
        "jst_now": jst_now,
        "date_is_today": date_str == jst_now,
        "recommended_date": latest_readable_date(),
        "has_readable_for_date": readable_path.is_file(),
        "date": date_str,
        "steps": steps_out,
        "note_steps": note_steps_out,
        "completed_count": done,
        "total_steps": len(STEPS),
        "note_completed_count": note_done,
        "note_total_steps": len(NOTE_STEPS),
        "note_gate": note_gate,
        "note_publish_ready": note_publish_ready,
        "note_manuscript": note_manuscript,
        "publish_ready": publish_ready,
        "trust_score": trust_score,
        "applied": applied,
        "collected_sources": collected_sources,
    }


def _note_draft_path(date_str: str, kind: str = "free") -> Path:
    if kind == "paid":
        return ROOT / "drafts" / f"{date_str}-note-paid-draft.md"
    return ROOT / "drafts" / f"{date_str}-note-free-draft.md"


def _manuscript_entry(date_str: str, kind: str, label: str) -> dict:
    rel = f"drafts/{date_str}-note-paid-draft.md" if kind == "paid" else f"drafts/{date_str}-note-free-draft.md"
    path = ROOT / rel
    exists = path.is_file()
    return {
        "kind": kind,
        "path": rel,
        "absolute": str(path.resolve()),
        "exists": exists,
        "bytes": path.stat().st_size if exists else 0,
        "label": label,
    }


def open_in_os(path: Path, mode: str) -> tuple[bool, str]:
    if not path.is_file():
        return False, "ファイルがありません"
    try:
        path.resolve().relative_to(ROOT.resolve())
    except ValueError:
        return False, "パスが不正です"
    try:
        if sys.platform == "darwin":
            if mode == "reveal":
                cmd = ["open", "-R", str(path)]
            elif mode == "editor":
                cmd = ["open", "-e", str(path)]
            elif mode == "cursor":
                # 「cursor」は後方互換。既定は Cursor を起動しない（別ウィンドウ・更新通知を避ける）。
                prefer = os.environ.get("NOTE_OPEN_APP", "").strip()
                if prefer:
                    cmd = ["open", "-a", prefer, str(path)]
                    subprocess.run(cmd, check=False)
                    return True, prefer
                if os.environ.get("NOTE_USE_CURSOR", "").lower() in ("1", "true", "yes"):
                    for app in ("Cursor", "Visual Studio Code", "Code"):
                        if (Path("/Applications") / f"{app}.app").exists():
                            cmd = ["open", "-a", app, str(path)]
                            subprocess.run(cmd, check=False)
                            return True, app
                cmd = ["open", "-e", str(path)]
            else:
                cmd = ["open", str(path)]
        elif sys.platform.startswith("linux"):
            cmd = ["xdg-open", str(path.parent if mode == "reveal" else path)]
        else:
            return False, "この OS では自動で開けません。パスを Finder / エクスプローラで開いてください。"
        subprocess.run(cmd, check=False)
        return True, "OK"
    except Exception as exc:
        return False, str(exc)


def _open_mac_url(url: str) -> bool:
    if not url or url in ("—", "-"):
        return False
    try:
        if sys.platform == "darwin":
            subprocess.run(["open", url], check=False)
            return True
    except Exception:
        pass
    return False


def _script_env() -> dict[str, str]:
    env = os.environ.copy()
    browsers = ROOT / ".playwright-browsers"
    if browsers.is_dir():
        env.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(browsers))
    return env


def run_script(script: str, date_str: str) -> tuple[int, str]:
    proc = subprocess.run(
        [_preferred_python(), str(ROOT / "scripts" / script), "--date", date_str],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=_script_env(),
    )
    out = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode, out.strip()


def run_note_draft_push(date_str: str) -> tuple[int, str]:
    """⑱: headed browser — do not capture stdout (Playwright UI)."""
    log_path = RUNTIME_DIR / f"note-draft-push-{date_str}.log"
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w", encoding="utf-8") as logf:
        proc = subprocess.run(
            [_preferred_python(), str(ROOT / "scripts" / "note_draft_push.py"), "--date", date_str],
            cwd=ROOT,
            env=_script_env(),
            stdout=logf,
            stderr=subprocess.STDOUT,
        )
    tail = log_path.read_text(encoding="utf-8", errors="replace")[-4000:] if log_path.is_file() else ""
    return proc.returncode, tail.strip()


def run_collect(date_str: str) -> tuple[int, str]:
    return run_script("collect.py", date_str)


def run_scrape(date_str: str) -> tuple[int, str]:
    return run_script("scrape_collect.py", date_str)


def run_trust_rate(date_str: str) -> tuple[int, str]:
    return run_script("trust_rate.py", date_str)


def run_note_url_lint(date_str: str) -> tuple[int, str, dict | None]:
    code, out = run_script("note_url_lint.py", date_str)
    lint_path = ROOT / "data" / "raw" / date_str / "note-url-lint.json"
    summary = None
    if lint_path.is_file():
        try:
            summary = json.loads(lint_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return code, out, summary


def orchestrator_prompt(date_str: str) -> str:
    return f"""日次パイプライン実行。日付={date_str}（JST）。

順番のみ・並列禁止。docs/01-エージェント構成案.md の本番10段に従う。
data/raw/{date_str}/sources.json および sources-trusted.json があれば news-collector / source-trust-rater はスキップ可。

3. trend-context-analyst
4. trend-article-writer（英・URL）
5. en-ja-translator
6. ai-tech-specialist
7. translation-reviewer（PASS）
8. plain-language-editor
9. editor-in-chief（PASS）
10. auditor（PASS）

翻訳 FAIL → 5〜7 最大2回。EIC FAIL → 8 最大2回。監査 FAIL → 4 または 5 から再開。
11. quality-panel-reviewer（任意）
12. third-party-evidence-finder（二次ソース照合メモ）
   ※ 一気通貫ボタンでは手順2直後に `third_party_context.py` が `data/raw/…/third-party-context.md` を生成済みのことがあります。
   その場合は 12 は evidence-finder による追記・照合のみ（スクリプト再実行は不要）。

docs/05-記事品質査読仕様.md と article-citations-required を厳守。
PASS まで「公開可能」と言わない（no-hallucination-publish）。"""


def _start_pipeline_background(
    date_str: str,
    *,
    use_scrape: bool = False,
    with_note: bool = False,
    with_applied: bool = False,
) -> None:
    from ui_session import mark_run_started

    if use_scrape:
        mark_run_started(date_str)
    cmd = [
        _preferred_python(),
        str(ROOT / "scripts" / "run_daily_pipeline.py"),
        "--date",
        date_str,
        "--quality-panel-agent",
    ]
    if use_scrape:
        cmd.append("--use-scrape")
    if with_note:
        cmd.append("--with-note")
        cmd.append("--skip-note-upload")
    if with_applied:
        cmd.append("--with-applied")
    subprocess.run(cmd, cwd=ROOT)


def _x_post_payload(date_str: str) -> dict:
    if not _generate_x_post:
        return {"ok": False, "error": "note_x_post module missing"}
    if not _note_draft_path(date_str, "free").is_file():
        return {"ok": False, "date": date_str, "error": "note-free-draft がありません"}
    try:
        result = _generate_x_post(date_str, write_file=True)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": f"note_x_post: {exc}"}
    return result


class Handler(BaseHTTPRequestHandler):
    def _x_post_json(self, date_str: str) -> None:
        result = _x_post_payload(date_str)
        code = 200 if result.get("ok") else 404
        return self._send_json(code, result)

    def log_message(self, format: str, *args) -> None:
        if args and str(args[0]).startswith("POST /api/collect"):
            print(f"[collect] {args[0]} {args[1]}")

    def log_error(self, format: str, *args) -> None:
        print(f"[error] {format % args}")

    def _send_json(self, code: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path, content_type: str) -> None:
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            return self._send_file(PROTOTYPE / "index.html", "text/html; charset=utf-8")
        if parsed.path == "/app.js":
            return self._send_file(PROTOTYPE / "app.js", "application/javascript; charset=utf-8")
        if parsed.path == "/styles.css":
            return self._send_file(PROTOTYPE / "styles.css", "text/css; charset=utf-8")
        if parsed.path == "/api/meta":
            return self._send_json(
                200,
                {
                    "service": "ai-article-ag-prototype",
                    "ui_version": UI_VERSION,
                    "note_track": True,
                    "note_agents": [s["agent"] for s in NOTE_STEPS[1:]],
                },
            )
        if parsed.path == "/api/status":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            return self._send_json(200, pipeline_status(date_str))
        if parsed.path == "/api/dates":
            raw = ROOT / "data" / "raw"
            dates = sorted([p.name for p in raw.iterdir() if p.is_dir()], reverse=True) if raw.is_dir() else []
            return self._send_json(200, {"dates": dates})
        if parsed.path == "/api/pipeline/job":
            job = _read_job()
            return self._send_json(200, job or {"state": "idle"})
        if parsed.path == "/api/pipeline/automation":
            load_env = ROOT / ".env"
            has_key = bool(os.environ.get("CURSOR_API_KEY"))
            if load_env.is_file() and not has_key:
                for line in load_env.read_text(encoding="utf-8", errors="replace").splitlines():
                    if line.startswith("CURSOR_API_KEY=") and line.split("=", 1)[1].strip():
                        has_key = True
            return self._send_json(
                200,
                {
                    "cursor_api_configured": has_key,
                    "cursor_agent_model": os.environ.get("CURSOR_AGENT_MODEL", "composer-2.5"),
                    "primary_endpoint": "/api/pipeline/end-to-end",
                    "steps_auto_without_key": "1,2,11(structural),12,13(script),16b(lint)",
                    "steps_need_cursor_sdk": "3-10 + 14-16 (note)",
                    "end_to_end": "収集→動向記事→応用記事→note（貼り付け不要）",
                    "setup": "config/env.example → .env に CURSOR_API_KEY。pip install -r requirements.txt",
                },
            )
        if parsed.path == "/api/note/draft":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            kind = (qs.get("kind") or ["free"])[0]
            if kind == "xpost":
                return self._x_post_json(date_str)
            if kind not in ("free", "paid"):
                return self._send_json(400, {"ok": False, "error": "kind must be free or paid"})
            p = _note_draft_path(date_str, kind)
            if not p.is_file():
                return self._send_json(404, {"ok": False, "date": date_str, "path": str(p.relative_to(ROOT)), "error": "not found"})
            text = p.read_text(encoding="utf-8", errors="replace")
            return self._send_json(
                200,
                {
                    "ok": True,
                    "date": date_str,
                    "path": str(p.relative_to(ROOT)),
                    "absolute": str(p.resolve()),
                    "content": text,
                    "chars": len(text),
                },
            )
        if parsed.path == "/api/note/x-post":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            return self._x_post_json(date_str)
        if parsed.path == "/api/note/plan":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            plan_path = ROOT / "drafts" / f"{date_str}-note-plan.json"
            if plan_path.is_file():
                import json as _json

                return self._send_json(200, _json.loads(plan_path.read_text(encoding="utf-8")))
            ok, errs = _note_gates_ok(date_str) if _note_gates_ok else (False, ["module missing"])
            return self._send_json(
                200,
                {"date": date_str, "gates_ok": ok, "gate_errors": errs, "assets": {}, "generated": False},
            )
        if parsed.path == "/api/note/metrics-sheet":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            try:
                from note_metrics_sheet import run as _metrics_sheet_run

                _metrics_sheet_run(date_str)
            except ImportError:
                return self._send_json(503, {"error": "note_metrics_sheet unavailable"})
            p = ROOT / "drafts" / f"{date_str}-note-metrics-template.md"
            body = p.read_text(encoding="utf-8") if p.is_file() else ""
            return self._send_json(200, {"date": date_str, "path": str(p.relative_to(ROOT)), "ok": p.is_file()})
        if parsed.path == "/api/note/prompt":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            prompt = f"""note 記事編集（⑭）。日付={date_str}。

前提: translation-signoff / editorial-integrity / auditor がすべて PASS。
入力: drafts/{date_str}-readable.md、drafts/{date_str}-note-free-outline.md、drafts/{date_str}-note-series.md
サブ: note-article-editor を起動。

必読: docs/note-article/note-publish-packaging.md（リード→今日の結論→出典前提、メタ禁止、有料便益1行）

出力:
- drafts/{date_str}-note-free-draft.md（無料 note・公開用。末尾 _正本: 行禁止）
- drafts/{date_str}-note-paid-outline.md（有料目次のみ）
- drafts/{date_str}-note-prompts.md

完了前: python3 scripts/note_fact_phrase_lint.py --date {date_str} が OK になるまで メタ・内部語を除去。
事実・数値・URL は readable の範囲のみ。"""
            return self._send_json(200, {"date": date_str, "prompt": prompt})
        if parsed.path == "/api/note/prompt-readability":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            prompt = f"""note 読みやすさチェック（⑮）。日付={date_str}。

サブ: note-readability-checker を起動（note-article-editor と同一ターン可・改善のみ）。

入力: drafts/{date_str}-note-free-draft.md（事実の正本は readable）
出力: drafts/{date_str}-note-readability-review.md（PASS/FAIL・指摘のみ。本文は編集しない）"""
            return self._send_json(200, {"date": date_str, "prompt": prompt})
        if parsed.path == "/api/note/prompt-revision":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            gate = _build_note_gate(date_str) if _build_note_gate else {}
            reasons = "\n".join(f"- {r}" for r in gate.get("rollback", {}).get("reasons", [])[:12])
            rr = ROOT / f"drafts/{date_str}-note-readability-review.md"
            pp = ROOT / f"drafts/{date_str}-note-pre-publish-checklist.md"
            prompt = f"""note 差し戻し修正（⑭・再実行）。日付={date_str}。

⑮または⑯が FAIL です。`drafts/{date_str}-note-free-draft.md` を修正（readable の事実・数値・URL は変えない）。
修正後、別メッセージで ⑮ → ⑯ を順に再実行。

レビュー参照:
- {rr.relative_to(ROOT) if rr.is_file() else "（⑮未）"}
- {pp.relative_to(ROOT) if pp.is_file() else "（⑯未）"}

指摘サマリ:
{reasons or "- 詳細は上記 review ファイルを開く"}

出力: 更新済み note-free-draft のみ（readable は触らない）。"""
            return self._send_json(200, {"date": date_str, "prompt": prompt})
        if parsed.path == "/api/note/prompt-fact-check":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            prompt = f"""note 公開前ファクトチェック（⑯）。日付={date_str}。

サブ: note-pre-publish-fact-checker を起動。

入力:
- drafts/{date_str}-note-free-draft.md
- drafts/{date_str}-readable.md
- data/raw/{date_str}/sources-trusted.json（根拠行用）
- 任意: data/raw/{date_str}/note-url-lint.json（⑯b・UI で事前実行可）

手順:
1. `python scripts/note_fc_evidence.py --date {date_str}` で根拠行ひな型を生成
2. チェック表の各 FC 行に **根拠列**（[Sx] + snippet/骨子抜粋）を埋める
3. checklist 末尾に `## 根拠行（再現用・⑯ 付録）` を載せる（evidence と整合）

出力:
- drafts/{date_str}-note-pre-publish-checklist.md（Verdict PASS/FAIL）
- 更新: drafts/{date_str}-note-fc-evidence.md

**PASS の意味:** note ≡ readable の整合のみ。一次 HTML 全文の再証明ではない。"""
            return self._send_json(200, {"date": date_str, "prompt": prompt})
        if parsed.path == "/api/note/prompt-sales-quality":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            prompt = f"""note 販売品質レビュー（⑯′・参考）。日付={date_str}。

サブ: note-sales-quality-reviewer を起動。

入力:
- drafts/{date_str}-note-free-draft.md
- drafts/{date_str}-note-series.md
- drafts/{date_str}-note-competitor-brief.md（あれば）
- drafts/{date_str}-note-paid-outline.md
- 任意: `python scripts/note_sales_scaffold.py --date {date_str} --write` の結果

スキーマ: docs/note-article/sales-quality-gate.md（SQ-01〜05）

出力:
- drafts/{date_str}-note-sales-quality.md（Verdict PASS/FAIL）

**重要:** ファクト・数値・URL は変更しない。⑯投稿ゲートを上書きしない参考ゲート。"""
            return self._send_json(200, {"date": date_str, "prompt": prompt})
        if parsed.path == "/api/note/prompt-differentiation":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            prompt = f"""競合差分・独自価値（⑬b）。日付={date_str}。

サブ: note-differentiation-analyst を起動。

前提: `python scripts/note_value_pack.py --date {date_str}` 済み推奨

入力:
- drafts/{date_str}-note-differentiation-report.md
- drafts/{date_str}-note-competitor-brief.md
- drafts/{date_str}-note-free-draft.md（照合のみ・編集しない）

手順:
1. note / Zenn / Qiita で類似記事を検索（URL 最低2件）
2. competitor-brief の記録表を更新
3. differentiation-report に「競合照合結果」を追記

出力: 上記2ファイル更新（note 本文は触らない）

docs/note-article/differentiation-value-pack.md"""
            return self._send_json(200, {"date": date_str, "prompt": prompt})
        if parsed.path == "/api/note/prompt-improvement":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            prompt = f"""note 改善分析（⑰）。日付={date_str}。

前提: 公開済み。drafts/{date_str}-note-metrics-template.md に数値入力済み。
サブ: note-improvement-analyst のみ（note-article-editor と同一ターン禁止）。

入力: メトリクスシート、note-metrics-input.yaml（任意）、note-free-draft
出力: drafts/{date_str}-note-improvement-report.md

施策提案と検証KPIのみ。readable の直接編集・販売力の断定禁止。"""
            return self._send_json(200, {"date": date_str, "prompt": prompt})
        if parsed.path == "/api/quality/report":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            if not _quality_report:
                return self._send_json(503, {"error": "quality_review_report unavailable"})
            session = _session_for_date(date_str)
            return self._send_json(200, _quality_report(date_str, session=session))
        if parsed.path == "/api/orchestrator-prompt":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            return self._send_json(
                200,
                {
                    "date": date_str,
                    "prompt": orchestrator_prompt(date_str),
                    "project_root": str(ROOT),
                    "cursor_hint": "手動フォールバック時のみ。通常は一気通貫ボタンを使用してください。",
                },
            )
        self.send_error(404)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/ui/reset":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            archive_flag = (qs.get("archive") or ["0"])[0].lower() not in ("0", "false", "no")
            session = _reset_ui_session(date_str, archive=archive_flag)
            return self._send_json(200, {"ok": True, "session": session, "status": pipeline_status(date_str)})
        if parsed.path == "/api/scrape":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            print(f"full scrape started for {date_str}")
            code, output = run_scrape(date_str)
            print(f"full scrape finished for {date_str} exit={code}")
            steps_log = [output]
            ok = code == 0
            if ok:
                tr_code, tr_out = run_trust_rate(date_str)
                steps_log.append(tr_out)
                ok = tr_code == 0 and ok
                ap_code, ap_out = run_script("applied_topic_picker.py", date_str)
                steps_log.append(ap_out)
                ok = ap_code == 0 and ok
            status = pipeline_status(date_str)
            return self._send_json(
                200 if ok else 500,
                {
                    "ok": ok,
                    "output": "\n".join(s for s in steps_log if s),
                    "status": status,
                    "chained": ["scrape", "trust-rate", "applied-topics"] if code == 0 else ["scrape"],
                    "next_action": "記事・監査は「▶ 今日のフル実行」（CURSOR_API_KEY 要）または班長依頼文",
                },
            )
        if parsed.path == "/api/collect":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            print(f"RSS collect started for {date_str}")
            code, output = run_collect(date_str)
            print(f"RSS collect finished for {date_str} exit={code}")
            status = pipeline_status(date_str)
            return self._send_json(200 if code == 0 else 500, {"ok": code == 0, "output": output, "status": status})
        if parsed.path == "/api/trust-rate":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            print(f"trust-rate started for {date_str}")
            code, output = run_trust_rate(date_str)
            print(f"trust-rate finished exit={code}")
            status = pipeline_status(date_str)
            return self._send_json(200 if code == 0 else 500, {"ok": code == 0, "output": output, "status": status})
        if parsed.path == "/api/note/value-pack":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            try:
                from note_value_pack import run as _value_pack_run
            except ImportError:
                return self._send_json(503, {"ok": False, "error": "note_value_pack unavailable"})
            payload = _value_pack_run(date_str)
            return self._send_json(
                200,
                {"ok": True, "pack": payload, "status": pipeline_status(date_str)},
            )
        if parsed.path == "/api/note/sales-scaffold":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            try:
                from note_sales_scaffold import check_sq, render
            except ImportError:
                return self._send_json(503, {"ok": False, "error": "note_sales_scaffold unavailable"})
            rows = check_sq(date_str)
            body = render(date_str, rows)
            out = ROOT / "drafts" / f"{date_str}-note-sales-quality.md"
            out.write_text(body, encoding="utf-8")
            return self._send_json(
                200,
                {
                    "ok": True,
                    "path": str(out.relative_to(ROOT)),
                    "sq_fail_count": sum(1 for r in rows if not r["pass"]),
                    "status": pipeline_status(date_str),
                },
            )
        if parsed.path == "/api/note/open-draft":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            mode = (qs.get("mode") or ["open"])[0]
            kind = (qs.get("kind") or ["free"])[0]
            if mode not in ("open", "reveal", "cursor", "editor"):
                return self._send_json(400, {"ok": False, "error": "mode must be open, reveal, cursor, or editor"})
            if kind not in ("free", "paid"):
                return self._send_json(400, {"ok": False, "error": "kind must be free or paid"})
            p = _note_draft_path(date_str, kind)
            ok, msg = open_in_os(p, mode)
            return self._send_json(
                200 if ok else 404,
                {"ok": ok, "path": str(p.relative_to(ROOT)), "absolute": str(p.resolve()), "mode": mode, "message": msg},
            )
        if parsed.path == "/api/note/url-lint":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            print(f"note url-lint started for {date_str}")
            code, output, summary = run_note_url_lint(date_str)
            status = pipeline_status(date_str)
            ok = bool(summary and summary.get("all_ok"))
            if summary and summary.get("skipped"):
                ok = True
            print(f"note url-lint finished exit={code} fails={summary.get('fail_count') if summary else '?'}")
            return self._send_json(
                200 if code == 0 else 500,
                {"ok": ok and code == 0, "output": output, "url_lint": summary, "status": status},
            )
        if parsed.path == "/api/note/fc-evidence":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            try:
                from note_fc_evidence import run as _fc_run
                from note_fc_evidence import append_to_checklist as _fc_append
            except ImportError:
                return self._send_json(503, {"ok": False, "error": "note_fc_evidence unavailable"})
            body = _fc_run(date_str)
            _fc_append(date_str)
            path = ROOT / "drafts" / f"{date_str}-note-fc-evidence.md"
            return self._send_json(
                200,
                {
                    "ok": True,
                    "path": str(path.relative_to(ROOT)),
                    "chars": len(body),
                    "status": pipeline_status(date_str),
                },
            )
        if parsed.path == "/api/note/draft-push":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            code, output = run_note_draft_push(date_str)
            status = pipeline_status(date_str)
            opened = code == 0
            return self._send_json(
                200 if code == 0 else 202,
                {
                    "ok": code == 0,
                    "code": code,
                    "log_tail": output[-3000:] if output else "",
                    "status": status,
                    "opened_browser": opened,
                },
            )
        if parsed.path == "/api/note/open-site-draft":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            gate = _build_note_gate(date_str) if _build_note_gate else {}
            du = gate.get("draft_upload") or {}
            st = gate.get("site_target") or {}
            url = (du.get("edit_url") or st.get("edit_url") or "").strip()
            nid = du.get("note_id") or st.get("note_id")
            if not url and nid:
                url = f"https://editor.note.com/notes/{nid}/edit/"
            if not url:
                return self._send_json(
                    404,
                    {
                        "ok": False,
                        "error": "note 下書き URL がありません。⑱（下書きを note に作成）を実行してください。",
                        "status": pipeline_status(date_str),
                    },
                )
            ok = _open_mac_url(url)
            return self._send_json(
                200,
                {"ok": ok, "url": url, "message": "ブラウザで note の下書きを開きました" if ok else url},
            )
        if parsed.path == "/api/note/generate":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            if not _note_publish_run:
                return self._send_json(503, {"ok": False, "error": "note_publish_assets unavailable"})
            code = _note_publish_run(date_str)
            plan_path = ROOT / "drafts" / f"{date_str}-note-plan.json"
            plan = json.loads(plan_path.read_text(encoding="utf-8")) if plan_path.is_file() else {}
            return self._send_json(200 if code == 0 else 202, {"ok": code == 0, "code": code, "plan": plan})
        if parsed.path in ("/api/pipeline/run", "/api/pipeline/full-refresh", "/api/pipeline/end-to-end"):
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [default_date()])[0]
            use_scrape = parsed.path in ("/api/pipeline/full-refresh", "/api/pipeline/end-to-end")
            with_note = parsed.path == "/api/pipeline/end-to-end" or (
                parsed.path == "/api/pipeline/full-refresh"
                and (qs.get("with_note") or ["1"])[0] not in ("0", "false", "no")
            )
            with_applied = parsed.path == "/api/pipeline/end-to-end" or (
                parsed.path == "/api/pipeline/full-refresh"
                and (qs.get("with_applied") or ["1"])[0] not in ("0", "false", "no")
            )
            job = _read_job()
            if job and job.get("state") == "running":
                return self._send_json(409, {"ok": False, "error": "パイプライン実行中", "job": job})
            if use_scrape and (with_note or with_applied):
                from ui_session import mark_run_started

                mark_run_started(date_str)
            target = _start_pipeline_background
            t = threading.Thread(
                target=target,
                kwargs={
                    "date_str": date_str,
                    "use_scrape": use_scrape,
                    "with_note": with_note,
                    "with_applied": with_applied,
                },
                daemon=True,
            )
            t.start()
            msg = (
                "一気通貫: 各社HP/GitHub/Zenn/note を収集→動向記事→応用記事→note 準備（貼り付け不要）を開始しました。"
                if use_scrape and (with_note or with_applied)
                else (
                    "最新収集→記事生成（手順3〜12）を開始しました。"
                    if use_scrape
                    else "フルパイプラインを開始しました。進捗は自動更新されます。"
                )
            )
            return self._send_json(
                202,
                {
                    "ok": True,
                    "message": msg,
                    "date": date_str,
                    "mode": "full-refresh" if use_scrape else "pipeline",
                },
            )
        self.send_error(404)


def main() -> None:
    import errno

    server = None
    bound_port = PORT
    for port in range(PORT, PORT + 20):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            bound_port = port
            break
        except OSError as exc:
            if exc.errno != errno.EADDRINUSE:
                raise
    if server is None:
        raise SystemExit(f"Ports {PORT}–{PORT + 19} are in use; set PORT= to another base.")
    if bound_port != PORT:
        print(f"Note: {PORT} was busy; using {bound_port}")
    write_runtime(bound_port)
    print(f"Prototype: http://127.0.0.1:{bound_port}")
    server.serve_forever()


if __name__ == "__main__":
    main()