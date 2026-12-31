#!/usr/bin/env python3
"""Cursor Agent: applied-article-writer (S3) + applied-fact-gate (S4)."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from env_loader import load_dotenv  # noqa: E402


def build_prompt(date_str: str, *, revision: bool = False) -> str:
    rev = ""
    if revision:
        rev = f"""
**差し戻し:** `drafts/{date_str}-applied-signoff.md` が FAIL。`-applied-topics.md` のテーマは維持し、
`drafts/{date_str}/applied/` 内の稿のみ修正。新規 [Sx] URL・数値は sources-trusted にないものは禁止。
"""
    return f"""あなたは班長です。プロジェクト: {ROOT}

日付={date_str}（JST）。docs/08-応用記事一気通貫.md と applied-article-pipeline を遵守。
{rev}
前提: `data/raw/{date_str}/sources-trusted.json`、`drafts/{date_str}-applied-topics.md`、
動向稿 `drafts/{date_str}-readable.md`（監査 PASS）が存在。

**S3 applied-article-writer**（順番のみ）
- テーマごとに 1 ファイル: `drafts/{date_str}/applied/applied-NN-*.md`（stub を実稿に置換）
- 構造: リード / Facts [Sx] / Application [AP] / Try it / Sources 表
- 実務家向け（アプリ開発・エージェント運用に落とす）。事実は trusted の [Sx] のみ。所感は [AP] ラベル必須。

**S4 applied-fact-gate**（本文編集しない）
- 出力: `drafts/{date_str}-applied-signoff.md` に **Verdict: PASS** または FAIL
- [Sx] URL 整合、新規ファクトなし、[AP] 分離、readable との数値矛盾なし

FAIL 時は S3 へ1回差し戻し → S4 再実行。

完了: applied-signoff **Verdict: PASS** と、各 applied 稿が stub ではないこと。
"""


def run(date_str: str, *, revision: bool = False) -> tuple[int, str]:
    load_dotenv()
    api_key = os.environ.get("CURSOR_API_KEY", "").strip()
    if not api_key:
        return (3, "CURSOR_API_KEY 未設定")
    try:
        from cursor_sdk import Agent, AgentOptions, LocalAgentOptions
    except ImportError:
        return (4, "cursor-sdk 未インストール")

    print("Starting Cursor Agent for applied articles S3–S4…")
    result = Agent.prompt(
        build_prompt(date_str, revision=revision),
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
    p.add_argument("--revision", action="store_true")
    args = p.parse_args()
    code, out = run(args.date, revision=args.revision)
    print(out)
    sys.exit(code)


if __name__ == "__main__":
    main()