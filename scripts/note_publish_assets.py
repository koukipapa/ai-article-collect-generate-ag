#!/usr/bin/env python3
"""Step 13: note series, competitor brief, free outline, metrics template (no LLM)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _verdict_pass(path: Path) -> bool:
    return path.is_file() and "Verdict: PASS" in path.read_text(encoding="utf-8", errors="replace")


def _title_from_readable(text: str) -> str:
    m = re.search(r"^#\s+(.+)$", text, re.M)
    return m.group(1).strip() if m else "技術動向記事"


def _gates_ok(date: str) -> tuple[bool, list[str]]:
    errs = []
    r = ROOT / "drafts" / f"{date}-readable.md"
    if not r.is_file():
        errs.append("readable なし")
    for name, sub in (
        ("signoff", f"drafts/{date}-translation-signoff.md"),
        ("eic", f"drafts/{date}-editorial-integrity.md"),
        ("audit", f"audits/{date}-report.md"),
    ):
        if not _verdict_pass(ROOT / sub):
            errs.append(f"{name} PASS なし")
    return (len(errs) == 0, errs)


def build_series(date: str, title: str) -> str:
    return f"""# 記事シリーズ設計 — {date}

シリーズ名（案）: **AIエージェントはどう進化するのか — GitHub Copilot 公式記事から読む**

親記事（本日）: {title}

| # | タイトル案 | 種別 | 元ネタ | 目的 |
|---|------------|------|--------|------|
| 1 | GitHub Copilotのいま：Skills・Evals・Fusionの全体像 | 無料 | 本 readable 統合 | 理解・フォロー獲得 |
| 2 | エージェントに「学習ループ」を組み込む — Qubotから学ぶ | 無料 | [S1] | 仕組み・誤解防止（再学習≠学習ループ） |
| 3 | AIエージェントの品質をどう評価するか — Evalsの考え方 | 無料〜有料導線 | [S6] | テンプレ需要 |
| 4 | ベンチマーク・コスト・エネルギー推定の読み方 | 無料 | [S7] | 数字リテラシー |
| 5 | Copilot Skills 実践ガイド｜SKILL.md・Evals・改善プロンプト付き | **有料** | [S3][S6] 実践キット | 手順・サンプル・プロンプト |

## 回遊設計

- 各回末: 「シリーズ第n回」「次回: …」
- 第1回末: 第2〜5への目次リンク（公開順にアンカー）
- 有料第5回: 第1〜4の無料回からの導線のみ（事実の水増し禁止）
"""


def build_competitor_brief(date: str, title: str) -> str:
    return f"""# 競合・類似記事調査メモ — {date}

対象テーマ: {title}

**自動収集はしていません。** 公開前に人間または調査エージェントで以下を実行し、差別化を記入してください。

## 検索クエリ（例）

- note: `GitHub Copilot Skills`, `Copilot Fusion`, `Terminal-Bench`
- Zenn: `Copilot evals`, `エージェント ルーティング`
- Qiita: `GitHub Copilot 2026`, `Qubot`

## 差別化の軸（本プロジェクトの強み）

| 軸 | 競合記事で起きがちな問題 | 本稿の差 |
|----|-------------------------|----------|
| 正確性 | 複数記事を1ストーリーに混同 | 出典分離・確認状態ラベル |
| 数値 | 41% だけ切り取り | 条件表・補助照合の限界明示 |
| 実務 | 要約で終了 | シリーズ・有料導線・3軸 |

## 記録表（手動）

| プラットフォーム | URL | 公開日 | 重複度 | 差別化コメント |
|------------------|-----|--------|--------|----------------|
| note | | | | |
| Zenn | | | | |
| Qiita | | | | |
"""


def build_free_outline(date: str, title: str) -> str:
    return f"""# note 無料記事アウトライン — {date}

**編集方針:** `drafts/{date}-readable.md` の事実・ラベルを維持。リードと見出しだけ note 向けに調整。

## タイトル候補（A/B）

1. 【2026年12月】GitHub公式5本を読む：Qubot・Skills・Evals・Fusionルーティング
2. 要約で終わらせない GitHub Copilot — エージェント運用の4つの公式ストーリー

## リード（3行）

- フック: 「単一の最強モデル」だけが答案ではない、という公式の示唆
- 約束: 5本の公式記事を**混同せず**読み解く
- 行動: シリーズ第2回（Qubot）へ

## 本文構成（note 公開・docs/note-article/note-publish-packaging.md）

1. リード（散文3段落。「フック:」ラベル禁止）
2. **今日の結論**（要点表）— ファーストビューで早く
3. **出典の前提**（1ブロックに統合）
4. 各節：一次リンク + 本文 + 仕事への一言（**編集部の推論**）
5. シリーズ案内（有料は便益1行：チェックリスト・コピペ・作業短縮）
6. ソース一覧（URL）のみ（末尾に `_正本:` 行は禁止）

## 禁止

- 数値・URL の改変、独立検証の暗示
- trusted JSON / context-only / パイプライン手順番号 / 売れる保証メモ
- 有料本文の先出し
"""


def build_metrics_template(date: str) -> str:
    from note_metrics_sheet import SHEET_V2

    return SHEET_V2.format(date=date)


def run(date: str) -> int:
    ok, errs = _gates_ok(date)
    readable = ROOT / "drafts" / f"{date}-readable.md"
    title = _title_from_readable(readable.read_text(encoding="utf-8")) if readable.is_file() else ""

    plan = {
        "date": date,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "gates_ok": ok,
        "gate_errors": errs,
        "title": title,
        "assets": {},
    }

    if not ok:
        print("WARN: gates not fully PASS:", ", ".join(errs))

    out_files = {
        f"drafts/{date}-note-series.md": build_series(date, title),
        f"drafts/{date}-note-competitor-brief.md": build_competitor_brief(date, title),
        f"drafts/{date}-note-free-outline.md": build_free_outline(date, title),
        f"drafts/{date}-note-metrics-template.md": build_metrics_template(date),
    }
    for rel, body in out_files.items():
        p = ROOT / rel
        p.write_text(body, encoding="utf-8")
        plan["assets"][rel] = str(p.relative_to(ROOT))

    from note_metrics_sheet import build_calc_stub

    (ROOT / "drafts" / f"{date}-note-metrics-input.yaml").write_text(
        build_calc_stub(date), encoding="utf-8"
    )
    plan["assets"][f"drafts/{date}-note-metrics-input.yaml"] = (
        f"drafts/{date}-note-metrics-input.yaml"
    )

    plan_path = ROOT / "drafts" / f"{date}-note-plan.json"
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    plan["assets"]["drafts/" + f"{date}-note-plan.json"] = str(plan_path.relative_to(ROOT))

    print(json.dumps({"ok": ok, "plan": str(plan_path.relative_to(ROOT))}))
    return 0 if ok else 2


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    args = p.parse_args()
    sys.exit(run(args.date))


if __name__ == "__main__":
    main()