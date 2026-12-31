# 新チャット引き継ぎ — プロ5名評価に基づく改善

**プロジェクト:** AI記事収集生成AG  
**リポジトリ:** https://github.com/koukipapa/ai-article-collect-generate-ag  
**ローカル:** `/Users/apple/Projects/ai-article-collect-generate-ag`

---

## このチャットでやること（ユーザー予定）

プロ5名パネルレビュー（10点満点）をもとに、**有用性・精度を上げる改善**を実装・ドキュメント反映する。

**前チャットの設計経緯は参照不要。** 本ファイルと `docs/` / `.cursor/` が正本。業務要件は [`docs/03-業務要件.md`](03-業務要件.md)（v1.1）。

---

## 現行構成（2026-12-27 反映済み）

**班長:** メイン Agent（オーケストレーター）

**本番 10 段:** `docs/01-エージェント構成案.md` · プロトタイプ `prototype/`

**メタ（本番と同ターン禁止）:** `rules-author` / `skills-curator`

---

## プロ5名レビュー結果（2026-12-27）

| 視点 | 有用性 | 精度 |
|------|--------|------|
| オーケストレーション設計 | 7.0 | 8.0 |
| ファクトチェック・引用 | 6.5 | 8.5 |
| 翻訳・ローカライズ | 8.0 | 8.0 |
| 編集・プロダクト | 6.0 | 7.5 |
| 運用・自動化 | 5.5 | 6.5 |
| **平均** | **≈6.6** | **≈7.7** |

**総評:** 精度寄り設計は良い。**有用な記事**（選別・動向文脈・定刻運用）と **実装（RSS/収集）** が弱い。

採点原文: `docs/note-article/panel-review-2026-12-27.md`

---

## 改善タスク（パネル合意に近い優先3つ）

実装時は **1サブ＝1役**・**班長がオーケストレーション**・**Rules と矛盾させない**。

### 優先1 — 動向文脈（有用性・精度）

- **新サブ案:** `trend-context-analyst`（readonly）
- **役割:** 許可ソース（`trusted-sources.yaml` / trusted JSON）だけを根拠に、「今回のニュースと既知の技術動向の関係」を [Sx] 付きで整理し、`trend-article-writer` へ渡す
- **パイプライン:** `source-trust-rater` の **後**、`trend-article-writer` の **前** に挿入 → 以降の番号を繰り下げ
- **更新必須:** `daily-pipeline-order.mdc`, `english-source-japanese-article.mdc`（必要なら）, `docs/01`, `architecture-snapshot.md`, 班長コピペ

### 優先2 — 収集の実装（精度・運用）

- `config/trusted-sources.yaml` に RSS エンドポイントを具体化
- `scripts/collect`（例: Python）で `data/raw/YYYY-MM-DD/sources.json` を生成
- （任意）`.github/workflows/daily.yml` のスケルトン — 定刻は Cursor 外

### 優先3 — 平易化後の意味ずれ（精度）

- **案A:** `auditor` の手順に「plain-language 適用後の英日意味比較」を明示追加
- **案B:** 薄い `editor-in-chief`（readonly）を `plain-language-editor` と `auditor` の間に追加し、結論段落とテーゼのみ検証

`skills-curator` で Skill 重複を確認。`rules-author` で Rule 草案。

---

## 新チャットへの最初の依頼文（コピペ用）

```text
@docs/HANDOFF-新チャット用.md

AI記事収集生成AG の改善をお願いします。プロ5名レビュー（平均 有用性6.6 / 精度7.7）に基づき、HANDOFF の優先1→2→3 を順に実装してください。

- 新サブ trend-context-analyst とパイプライン・Rule・ドキュメント更新
- 収集スクリプトと trusted-sources の雛形
- 平易化後チェック（auditor 強化 or editor-in-chief）

完了ごとに docs/note-article/process-timeline.md に追記。初版5段パイプラインは復活させない。
```

---

## note 記事化ログ

制作過程: `docs/note-article/`（タイムライン・アウトライン・スクショ予定）

改善後は `process-timeline.md` に「レビュー反映」節を追記し、必要なら `architecture-snapshot.md` を更新。

---

## 触らないもの

- 別リポジトリ `cursor-subagents-note-course`（文化祭デモ教材）とは独立
- APIキー・`.env` をコミットしない
- メタ係を本番パイプラインと同ターンで混ぜない