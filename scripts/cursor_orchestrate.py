#!/usr/bin/env python3
"""Run Cursor Agent (local) for pipeline steps 3–10 (+ optional quality-panel)."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from env_loader import load_dotenv  # noqa: E402


def build_prompt(date_str: str, include_quality_panel: bool, *, refresh: bool = False) -> str:
    extra = ""
    if include_quality_panel:
        extra = """
11. quality-panel-reviewer（readonly）→ drafts/{date}-quality-panel.md に5視点採点（docs/05 参照）
""".format(date=date_str)
    refresh_note = ""
    if refresh:
        refresh_note = """
**再生成モード:** 直前に全チャネル収集済み。既存の drafts/{date_str}-* / audits/{date_str}-* があっても、
当日の sources-trusted.json に基づき手順3〜10を**上書き再実行**すること（古い稿をそのまま残さない）。
""".format(date_str=date_str)
    return f"""あなたは班長（オーケストレーター）です。プロジェクト: {ROOT}

日付={date_str}（JST）。**順番のみ・並列禁止**。.cursor/rules/daily-pipeline-order.mdc と docs/05-記事品質査読仕様.md を遵守。
{refresh_note}
手順1–2は済みとする（sources.json / sources-trusted.json あり）。

3. trend-context-analyst → drafts/{date_str}-trend-context.md
4. trend-article-writer（英語・事実/解釈分離）→ drafts/{date_str}-trend-draft.md
5. en-ja-translator → drafts/{date_str}-trend-ja-draft.md + ソース一覧
6. ai-tech-specialist → *-translation-tech-review.md
7. translation-reviewer → *-translation-signoff.md **Verdict: PASS**
8. plain-language-editor → *-readable.md（公式/編集/考察ラベルを維持）
9. editor-in-chief → *-editorial-integrity.md **PASS**
10. auditor → audits/{date_str}-report.md **PASS**
{extra}
記事: 製品混同禁止、ベンチマーク条件、出典の限界ブロック必須（article-citations-required）。
公開宣言はしない。
"""


def run(date_str: str, quality_panel: bool, *, refresh: bool = False) -> tuple[int, str]:
    load_dotenv()
    api_key = os.environ.get("CURSOR_API_KEY", "").strip()
    if not api_key:
        return (
            3,
            "CURSOR_API_KEY 未設定。.env.example を .env にコピーし Cursor API キーを設定してください。",
        )
    try:
        from cursor_sdk import Agent, AgentOptions, LocalAgentOptions
    except ImportError:
        return (
            4,
            "cursor-sdk 未インストール: pip install 'cursor-sdk>=0.1.0' を実行してください。",
        )

    prompt = build_prompt(date_str, quality_panel, refresh=refresh)
    print("Starting Cursor Agent (local). This may take several minutes...")
    result = Agent.prompt(
        prompt,
        AgentOptions(
            api_key=api_key,
            model=os.environ.get("CURSOR_AGENT_MODEL", "composer-2.5"),
            local=LocalAgentOptions(cwd=str(ROOT)),
        ),
    )
    summary = f"status={result.status}\n{result.result or ''}"
    ok_status = str(result.status).lower() in ("completed", "success", "done", "finished")
    return (0 if ok_status else 1, summary[:8000])


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    p.add_argument("--quality-panel", action="store_true")
    p.add_argument("--refresh", action="store_true", help="After full scrape; overwrite existing drafts")
    args = p.parse_args()
    code, out = run(args.date, args.quality_panel, refresh=args.refresh)
    print(out)
    sys.exit(code)


if __name__ == "__main__":
    main()