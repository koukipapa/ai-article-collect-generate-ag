#!/usr/bin/env python3
"""Generate or update note post-publish analytics sheet (template v2)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SHEET_V2 = """# 公開後効果測定・改善管理 — {date}

> **役割:** 制作エージェント（`note-article-editor`）の **出力ではない**。公開後に人間が数値を入力し、**`note-improvement-analyst`** が分析する。
> note の管理画面で取得できる範囲に合わせる。**PV はインプレッションに近く、完読率は公式には取れない**場合がある。

## 0. 記事メタ

| 項目 | 値 |
|------|-----|
| note URL | |
| 公開日 | |
| 種別 | 無料 / 有料 |
| 販売価格（税込） | |
| シリーズ | 第 n 回 / 名称 |
| 対応 readable | `drafts/{date}-readable.md` |
| 公開 note 稿 | `drafts/{date}-note-free-draft.md`（公開後パスをメモ） |

---

## 1. 流入（7日 / 30日）

| 流入元 | PV | 構成比 % | メモ |
|--------|-----|----------|------|
| note 内（おすすめ・ニュース） | | | |
| X（旧Twitter） | | | |
| 検索・タグ | | | |
| 外部リンク | | | |
| その他 | | | |
| **合計 PV** | | 100% | |

---

## 2. 基本指標（手入力）

| 指標 | 7日 | 30日 | データソース |
|------|-----|------|----------------|
| PV | | | note ダッシュボード |
| スキ | | | 同上 |
| コメント数 | | | 同上 |
| 有料購入数 | | | 該当時のみ |
| 記事経由フォロー増（推定） | | | 公開前後比較・note表示があれば |

---

## 3. 派生指標（PV > 0 のとき計算）

式は **スプレッドシート or `python scripts/note_metrics_calc.py --date {date}`** で再計算可。

| 指標 | 計算式 | 7日 | 30日 | 解釈の目安 |
|------|--------|-----|------|------------|
| スキ率 | スキ ÷ PV | | | 共感・保存意欲の代理 |
| コメント率 | コメント ÷ PV | | | 議論・疑問の多さ |
| フォロー転換率 | フォロー増 ÷ PV | | | 継続読者獲得 |
| 購入転換率 | 購入数 ÷ PV | | | 販売力（有料のみ） |
| 売上（円） | 購入数 × 販売価格 | | | 収益 |

**購入率のベンチは自作。** エージェント採点で販売力を保証しない。

---

## 4. ファネル・離脱（note で取れる範囲＋定性）

| 段階 | 観測方法 | 7日メモ | 仮説 |
|------|----------|---------|------|
| 一覧でタイトル表示 | PV | | タイトル・サムネ |
| 記事を開いた | （PV と同カウントに近い） | | リード一致率 |
| 中盤まで読んだ | 完読率は **非公開** → コメント・スキの質で推定 | | 見出し・長さ |
| CTA（フォロー・シリーズ） | クリック数は取得困難 → 次回PV・フォロー増で推定 | | CTA 文・位置 |
| 有料リンク | 購入数・購入率 | | 価格・期待値 |

### コメント分類（手動）

| 種別 | 件数 | 代表コメント要約 |
|------|------|------------------|
| 質問（技術） | | |
| 共感・スキ相当 | | |
| 誤解・訂正指摘 | | → **ファクトチェックエージェントへ** |
| 要望（続編） | | → **シリーズ企画へ** |

---

## 5. 改善仮説 ↔ 施策 ↔ 検証

| ID | 観測（数値） | 仮説 | 施策 | 担当エージェント | 検証（次回30日） |
|----|--------------|------|------|------------------|------------------|
| H1 | スキ率 < ○% | リードが長い | リードA/B | note-article-editor | スキ率 |
| H2 | 購入率低 | 有料の価値が不明 | 無料回に目次のみ明示 | note-article-editor | 購入率 |
| H3 | コメントに誤解 | Qubot=再学習 | 注記ボックス強調 | note-pre-publish-fact-check | 訂正コメント減 |

---

## 6. 改修タスク（役割分離）

**パイプライン `readable`（技術正本）** — 変更は **auditor / editor-in-chief** 経路のみ。改善エージェントは **提案書** に留める。

- [ ] `note-improvement-analyst` レポート作成 → `drafts/{date}-note-improvement-report.md`
- [ ] 必要なら `note-free-draft` 改修 → `note-article-editor`（**事実は readable 準拠**）
- [ ] 日本語の読みやすさ → `note-readability-checker`（note 稿のみ）
- [ ] 公開前 → `note-pre-publish-fact-check`（数値・URL・誤解表現）
- [ ] 改修後30日指標を上表 Hx に記入して **検証完了** とする

---

## 7. 改修履歴

| 版 | 日付 | 変更 | 7日スキ率 | 7日購入率 | 判定 |
|----|------|------|-----------|-----------|------|
| v1 初版 | | 公開 | | | |
| v2 | | | | | 改善 / 変化なし / 悪化 |
"""


def build_calc_stub(date: str) -> str:
    return f"""# note metrics calc inputs — {date}
# 数値を入れたら: python scripts/note_metrics_calc.py --date {date}

period_7d:
  pv: 0
  skills: 0
  comments: 0
  purchases: 0
  follow_delta: 0
  price_yen: 0

period_30d:
  pv: 0
  skills: 0
  comments: 0
  purchases: 0
  follow_delta: 0
  price_yen: 0
"""


def run(date: str) -> int:
    sheet = ROOT / "drafts" / f"{date}-note-metrics-template.md"
    sheet.write_text(SHEET_V2.format(date=date), encoding="utf-8")
    yaml_path = ROOT / "drafts" / f"{date}-note-metrics-input.yaml"
    yaml_path.write_text(build_calc_stub(date), encoding="utf-8")
    print(f"Wrote {sheet}")
    print(f"Wrote {yaml_path}")
    return 0


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    args = p.parse_args()
    sys.exit(run(args.date))


if __name__ == "__main__":
    main()