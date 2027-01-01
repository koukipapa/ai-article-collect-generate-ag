#!/usr/bin/env python3
"""Cursor Agent for note track ⑭ → ⑮ → ⑯ (no copy-paste)."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from env_loader import load_dotenv  # noqa: E402


def build_prompt(date_str: str, *, revision: bool = False) -> str:
    revision_block = ""
    if revision:
        revision_block = f"""
**差し戻し再実行:** 前回 ⑮または⑯が FAIL の可能性があります。
- `drafts/{date_str}-note-readability-review.md` と `drafts/{date_str}-note-pre-publish-checklist.md` を読み、
  `drafts/{date_str}-note-free-draft.md` のみ修正（readable の事実・数値・URL は変更禁止）。
- その後 ⑮・⑯ を再実行し、両方 **Verdict: PASS** まで。
"""
    return f"""あなたは班長（オーケストレーター）です。プロジェクト: {ROOT}

日付={date_str}（JST）。**順番のみ・並列禁止**。docs/07-note編集販売エージェント.md を遵守。
{revision_block}
前提: `drafts/{date_str}-readable.md` と translation-signoff / editorial-integrity / `audits/{date_str}-report.md` が **PASS**。
⑬資産は `drafts/{date_str}-note-free-outline.md` と `note-series.md` がある。**正本の事実は readable** — outline/series と矛盾する場合は readable を優先し、series を当日記事に合わせて更新してよい（新規数値・URL 禁止）。

手順（サブを順に起動。同一ターンで改善エージェントと混在しない）:

**⑭ note-article-editor** — `docs/note-article/note-publish-packaging.md` 厳守
入力: readable、note-free-outline、note-series（更新後可）
出力:
- `drafts/{date_str}-note-free-draft.md`
- `drafts/{date_str}-note-paid-outline.md`（目次のみ・本文なし）
- `drafts/{date_str}-note-prompts.md`

**⑭直後（必須・スクリプト）:** `python3 scripts/note_desk_polish.py --date {date_str}`
→ `note_desk_lint.py` が **OK** になるまでガードレール除去・[Sx]→[1]変換・読者UX（リード軽化・有料CTA抜粋・用語補足）を確認（FAIL なら ⑭ で直す）。

**⑮a note-readability-checker**（RR-PKG・packaging 観点。本文は編集しない）
出力: `drafts/{date_str}-note-readability-review.md` に **Verdict: PASS** または FAIL

⑮が FAIL なら note-article-editor で note-free-draft のみ改善（最大1回）→ ⑮再実行。

**⑮b note-pre-publish-fact-checker**（本文は編集しない）
先に実行: `python3 scripts/note_fc_evidence.py --date {date_str}`
任意: `python3 scripts/note_url_lint.py --date {date_str}`（⑯b）
`python3 scripts/note_fact_phrase_lint.py --date {date_str}` を確認
出力: `drafts/{date_str}-note-pre-publish-checklist.md` に **Verdict: PASS** または FAIL

⑯が FAIL なら ⑭へ差し戻し（1回）→ ⑮→⑯。

完了条件: ⑮と⑯の両方 **Verdict: PASS**。「note 投稿可能」とは言わない（人間投稿は⑰手前）。
"""


def run(date_str: str, *, revision: bool = False) -> tuple[int, str]:
    load_dotenv()
    api_key = os.environ.get("CURSOR_API_KEY", "").strip()
    if not api_key:
        return (
            3,
            "CURSOR_API_KEY 未設定。.env に Cursor API キーを設定してください。",
        )
    try:
        from cursor_sdk import Agent, AgentOptions, LocalAgentOptions
    except ImportError:
        return (
            4,
            "cursor-sdk 未インストール: pip install 'cursor-sdk>=0.1.0'",
        )

    prompt = build_prompt(date_str, revision=revision)
    print("Starting Cursor Agent for note track ⑭–⑯…")
    result = Agent.prompt(
        prompt,
        AgentOptions(
            api_key=api_key,
            model=os.environ.get("CURSOR_AGENT_MODEL", "composer-2.5"),
            local=LocalAgentOptions(cwd=str(ROOT)),
        ),
    )
    summary = f"status={result.status}\n{result.result or ''}"
    ok = str(result.status).lower() in ("completed", "success", "done", "finished")
    return (0 if ok else 1, summary[:8000])


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    p.add_argument("--revision", action="store_true", help="Retry after ⑮/⑯ FAIL")
    args = p.parse_args()
    code, out = run(args.date, revision=args.revision)
    print(out)
    sys.exit(code)


if __name__ == "__main__":
    main()