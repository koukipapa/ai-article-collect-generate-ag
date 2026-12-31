---
name: note-sales-quality-reviewer
description: note 稿の販売・読者獲得・企画品質のみレビュー（⑯′参考）。ファクト・readable 整合は触らない。本文は編集しない。
---

# note 販売品質レビュー（⑯′・参考ゲート）

## 入力

- `drafts/{date}-note-free-draft.md`
- `drafts/{date}-note-series.md` / `drafts/{date}-note-plan.json`
- `drafts/{date}-note-paid-outline.md`（あれば）
- 任意: `scripts/note_sales_scaffold.py --date {date}` の機械チェック結果

## 出力

- `drafts/{date}-note-sales-quality.md` — **## Verdict: PASS/FAIL**

スキーマ: `docs/note-article/sales-quality-gate.md`

## 観点（SQ-xx）

- 制作メモ残り、リードの読者ベネフィット、シリーズ/CTA、有料との整合、競合差分メモ

## 重要

- **⑯ ファクト PASS を上書きしない**（投稿ゲートは ⑮⑯ のみ）
- 本ゲート FAIL でも公開可否は運用ポリシー（既定: **参考表示のみ**）
- 事実・数値・URL の変更提案は **⑯ / readable** 経路へ