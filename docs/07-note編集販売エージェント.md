# note 編集・販売エージェント — 統合仕様（v1）

技術動向パイプライン（①〜⑫）の **監査ゲート PASS 後** にのみ起動する。**別トラック**（日次本番パイプラインと同一ターンで混在しない）。

## 目的

「ニュース要約」ではなく、**正確性を維持したまま**読者の興味・完読・回遊・購入・フォローにつなげる編集。同時に **シリーズ・多チャネル資産** を生成する。

| 追加機能 | 役割 | 実装 |
|---------|------|------|
| 競合記事調査 | note/Zenn/Qiita との差別化 | `note-competitor-brief.md` + 調査プロンプト |
| 記事シリーズ設計 | 単発→連載 | `note-series.md` |
| 公開後改善分析 | 流入・転換率・ファネル・検証ループ | `note-metrics-template.md` v2 + `note-metrics-input.yaml` |

**売れる保証はしない。** 採点・lint のみで販売力を断言しない。公開後メトリクスで検証する。

## 入力データ

| 入力 | パス | 必須 |
|------|------|------|
| 監査済み本文 | `drafts/{date}-readable.md` | はい |
| 翻訳ゲート | `drafts/{date}-translation-signoff.md` PASS | はい |
| 編集整合 | `drafts/{date}-editorial-integrity.md` PASS | はい |
| 監査 | `audits/{date}-report.md` PASS | はい |
| 品質レポート | `GET /api/quality/report` または lint | 推奨 |
| 英語骨子 | `drafts/{date}-trend-draft.md` | 任意 |
| 二次文脈 | `data/raw/{date}/third-party-context.md` | 任意 |

## 処理フロー（順番・並列禁止）

```text
⑬ note-publish-planner（本スクリプト / 班長起動）
   → drafts/{date}-note-plan.json
   → drafts/{date}-note-series.md
   → drafts/{date}-note-competitor-brief.md
   → drafts/{date}-note-free-outline.md
   → drafts/{date}-note-metrics-template.md

⑭ note-article-editor（サブ・Cursor）
   → drafts/{date}-note-free-draft.md   # 無料 note 向け（事実ラベル維持）
   → drafts/{date}-note-paid-outline.md  # 有料候補の目次のみ（本文は別執筆）
   → drafts/{date}-note-prompts.md    # 再利用プロンプト

⑮a note-readability-checker — note 稿の日本語・構成のみ
⑮b note-pre-publish-fact-checker — 数値・URL・誤解表現

⑱ **note-draft-uploader**（スクリプト `note_draft_push.py`）— ⑮⑯ PASS 後、eyecatch PNG + note.com **一時保存下書き**（公開しない）

⑯ 人間: note **公開**（下書きは⑱で作成済みの想定）

⑰ 公開後: メトリクス入力 → `note_metrics_calc.py` → **note-improvement-analyst**（制作と分離）
```

## 記事制作〜改善の6段（製品全体）

| # | 段階 | 担当 |
|---|------|------|
| 1 | AIニュース分析（収集・事実・監査） | パイプライン①〜⑫ |
| 2 | note 記事編集（企画・販売設計） | `note-article-editor` |
| 3 | readability チェック（note稿） | `note-readability-checker` ※`readable.md` とは別 |
| 4 | 公開前ファクトチェック | `note-pre-publish-fact-checker`（根拠行付録・PASS≠一次再証明） |
| 4b | URL 生存確認（任意） | `scripts/note_url_lint.py` / UI「⑯b」 |
| 4′ | 販売品質（参考） | `note-sales-quality-reviewer` + `docs/note-article/sales-quality-gate.md`（⑯を上書きしない） |
| 5 | 公開後効果測定 | 人間入力 + `note-metrics-template` v2 |
| 6 | 改善 | `note-improvement-analyst` → 改修は ②③④ へ差し戻し |

**制作エージェントと改善エージェントは同一ターンで動かさない**（自画自賛防止）。

## 出力画面（プロトタイプ）

- **査読レポート**（既存）— 信頼スコア・3軸
- **note 編集・販売**（新規）
  - ゲート可否（readable + 3 PASS）— **PASS の意味**を UI に明示（公開ゲート / note 投稿 / ⑯b / 根拠行）
  - 「note 資産を生成」ボタン → ⑬
  - ⑯b URL 生存・根拠行ひな型ボタン（`note_fc_evidence.py`）
  - **最終 note 原稿** — `drafts/{date}-note-free-draft.md` を Finder / コピー / プレビュー（`readable` とは別）
  - **⑬b 独自価値パック** — `note_value_pack.py` / 競合差分 `note-differentiation-analyst`（`docs/note-article/differentiation-value-pack.md`）
  - シリーズ5本プレビュー
  - 競合調査・メトリクスへのリンク
  - 班長依頼文コピー（⑭ `note-article-editor`）

## エージェント

| サブ | ファイル | 役割 |
|------|----------|------|
| `note-article-editor` | `.cursor/agents/note-article-editor.md` | readable → note 文体・リード・CTA |
| `note-readability-checker` | `.cursor/agents/note-readability-checker.md` | note 稿の読みやすさ |
| `note-pre-publish-fact-checker` | `.cursor/agents/note-pre-publish-fact-checker.md` | 公開直前の事実照合 |
| `note-improvement-analyst` | `.cursor/agents/note-improvement-analyst.md` | 公開後メトリクスのみ分析 |
| 班長 | メイン Agent | 段階ごとに **1サブずつ** 起動 |

メタ係（rules-author 等）は本フローに混ぜない。

## CLI / API

```bash
python3 scripts/note_publish_assets.py --date 2026-12-27
python3 scripts/note_metrics_sheet.py --date 2026-12-27
python3 scripts/note_metrics_calc.py --date 2026-12-27
curl "http://127.0.0.1:PORT/api/note/plan?date=2026-12-27"
curl -X POST "http://127.0.0.1:PORT/api/note/generate?date=2026-12-27"
```

## 品質原則（`note-article-editor`）

1. **出典の限界・確認状態・数値条件**を削らない（要約で丸めない）
2. 「班長」など内部用語を読者向けにしない（**`docs/note-article/note-publish-packaging.md`** 参照）
3. 有料・無料の境界：無料＝理解、有料＝手順・テンプレ（新規事実を足さない）。有料 CTA は **読者便益1行** を必ず付ける
4. CTA はフォロー・次回。構成は **リード→今日の結論→出典前提**
5. `note_fact_phrase_lint.py` FAIL のメタ・内部語は公開稿に残さない

## 3段階ロードマップ（製品）

| 段階 | 内容 |
|------|------|
| 第1 | 正確性（パイプライン①〜⑫） |
| 第2 | 価値判断・シリーズ（本仕様⑬〜⑭） |
| 第3 | 実践変換・メトリクス改善（⑯） |