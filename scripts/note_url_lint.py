#!/usr/bin/env python3
"""HTTP check for URLs in note-free-draft + sources-trusted (optional gate ⑯b)."""

from __future__ import annotations

import argparse
import json
import re
import ssl
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL_RE = re.compile(r"https://[^\s\)>\"]+")


def extract_urls_from_markdown(path: Path) -> list[str]:
    if not path.is_file():
        return []
    return sorted(set(URL_RE.findall(path.read_text(encoding="utf-8", errors="replace"))))


def trusted_urls(date: str) -> dict[str, str]:
    p = ROOT / "data" / "raw" / date / "sources-trusted.json"
    if not p.is_file():
        return {}
    data = json.loads(p.read_text(encoding="utf-8"))
    items: list = []
    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        items = list(data.get("primary") or data.get("sources") or [])
    out: dict[str, str] = {}
    for item in items:
        if isinstance(item, dict):
            sid = item.get("id") or item.get("source_id")
            url = item.get("url")
            if sid and url:
                out[str(sid)] = url
    return out


def probe_url(url: str, timeout: float = 15.0) -> dict:
    ctx = ssl.create_default_context()
    req = urllib.request.Request(
        url,
        method="HEAD",
        headers={"User-Agent": "ai-article-ag-note-url-lint/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return {
                "url": url,
                "ok": 200 <= resp.status < 400,
                "status": resp.status,
                "method": "HEAD",
                "final_url": resp.geturl(),
            }
    except urllib.error.HTTPError as e:
        if e.code in (405, 501):
            return probe_get(url, timeout)
        return {"url": url, "ok": False, "status": e.code, "method": "HEAD", "error": str(e.reason)}
    except Exception as e:
        return probe_get(url, timeout, head_failed=str(e))


def probe_get(url: str, timeout: float = 15.0, head_failed: str | None = None) -> dict:
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": "ai-article-ag-note-url-lint/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return {
                "url": url,
                "ok": 200 <= resp.status < 400,
                "status": resp.status,
                "method": "GET",
                "final_url": resp.geturl(),
                "head_note": head_failed,
            }
    except urllib.error.HTTPError as e:
        return {
            "url": url,
            "ok": False,
            "status": e.code,
            "method": "GET",
            "error": str(e.reason),
            "head_note": head_failed,
        }
    except Exception as e:
        return {"url": url, "ok": False, "status": None, "method": "GET", "error": str(e), "head_note": head_failed}


def run(date: str, skip_fetch: bool = False) -> dict:
    draft = ROOT / "drafts" / f"{date}-note-free-draft.md"
    urls_md = extract_urls_from_markdown(draft)
    trusted = trusted_urls(date)
    all_urls = sorted(set(urls_md) | set(trusted.values()))

    results = []
    if skip_fetch:
        for u in all_urls:
            results.append({"url": u, "ok": None, "skipped": True})
    else:
        for u in all_urls:
            results.append(probe_url(u))

    ok_n = sum(1 for r in results if r.get("ok") is True)
    fail_n = sum(1 for r in results if r.get("ok") is False)
    skipped = skip_fetch

    payload = {
        "date": date,
        "draft_path": str(draft.relative_to(ROOT)) if draft.is_file() else None,
        "trusted_count": len(trusted),
        "url_count": len(all_urls),
        "ok_count": ok_n,
        "fail_count": fail_n,
        "skipped": skipped,
        "all_ok": fail_n == 0 and not skipped and len(all_urls) > 0,
        "results": results,
        "trusted_ids": trusted,
    }

    out_dir = ROOT / "data" / "raw" / date
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "note-url-lint.json"
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    report_path = ROOT / "drafts" / f"{date}-note-url-lint-report.md"
    lines = [
        f"# note URL 生存確認 — {date}（⑯b・任意）",
        "",
        f"- 対象 URL 数: **{len(all_urls)}**",
        f"- 成功: **{ok_n}** / 失敗: **{fail_n}**" + ("（fetch スキップ）" if skipped else ""),
        f"- JSON: `data/raw/{date}/note-url-lint.json`",
        "",
        "> **注意:** ここで PASS しても「ページ内容が主張を裏付ける」ことは保証しません。HTTP 到達性のみ。",
        "",
        "| URL | 結果 | 状態 |",
        "|-----|------|------|",
    ]
    for r in results:
        if r.get("skipped"):
            st = "—"
            res = "skip"
        elif r.get("ok"):
            st = str(r.get("status", ""))
            res = "OK"
        else:
            st = str(r.get("status") or r.get("error", "fail"))
            res = "FAIL"
        lines.append(f"| {r['url']} | {res} | {st} |")
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    payload["report_path"] = str(report_path.relative_to(ROOT))
    return payload


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    ap.add_argument("--skip-fetch", action="store_true", help="オフライン時: URL 一覧のみ")
    args = ap.parse_args()
    p = run(args.date, skip_fetch=args.skip_fetch)
    print(json.dumps({"ok": p["all_ok"], "fail_count": p["fail_count"], "url_count": p["url_count"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()