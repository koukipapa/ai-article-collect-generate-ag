# 現行構成スナップショット（2026-12-27 · パネル反映後）

note 掲載時は **この版のみ** を正とする。

## 班長

メイン Agent（オーケストレーター）

## 本番 10 段

| # | サブ | 役割 |
|---|------|------|
| 1 | news-collector | 日次収集（`scripts/collect.py`） |
| 2 | source-trust-rater | 信頼判定 |
| 3 | trend-context-analyst | 動向文脈 |
| 4 | trend-article-writer | 英語骨子・URL |
| 5 | en-ja-translator | 日本語・URL一覧 |
| 6 | ai-tech-specialist | 技術用語レビュー |
| 7 | translation-reviewer | 翻訳責任 PASS/FAIL |
| 8 | plain-language-editor | 平易化 |
| 9 | editor-in-chief | 平易化後意味整合 |
| 10 | auditor | 最終監査 |

## 収集・CI

- `config/trusted-sources.yaml` — RSS エンドポイント
- `scripts/collect.py` / `make collect`
- `.github/workflows/daily.yml` — 定刻収集スケルトン

## プロトタイプ UI

- `prototype/` — パイプライン状態ダッシュボード（`make prototype`）

## メタ

- rules-author / skills-curator（本番と同ターン禁止）

## Rules

- daily-pipeline-order.mdc
- english-source-japanese-article.mdc
- no-hallucination-publish.mdc
- article-citations-required.mdc