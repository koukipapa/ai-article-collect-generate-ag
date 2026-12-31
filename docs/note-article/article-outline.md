# note 記事アウトライン案

## タイトル案

1. **【設計公開】AI記事収集生成AG — 英語RSSを日本語記事にするサブエージェント10段パイプライン**
2. Cursorで監査役を挟むまで：ハルシネーションを下げる記事工場のつくり方
3. 班長1人＋サブ10体：技術動向記事を役割分担で書く（翻訳責任ゲート付き）

## 無料エリア

- なぜ「班長＋サブ」か（文化祭の実行委員長たとえは別記事へリンク可）
- 業務要件 v1.1（収集・信頼・動向文脈・翻訳・監査・定刻運用）— 正本 `docs/03-業務要件.md`
- **現行構成図のみ**（10段。初版5段は載せない）
- プロトタイプ UI（`prototype/`）スクショ
- プロレビュー要約（6.6 / 7.7）

## 有料・後半案

- `.cursor/agents/*.md` の書き方テンプレ
- 班長へのコピペ依頼文全文
- Rule 4本の役割
- 失敗パターン（翻訳 FAIL・監査 FAIL の差し戻し）

## 埋め込む GitHub

`https://github.com/koukipapa/ai-article-collect-generate-ag`

## スクショ予定（自分で撮る）

- [ ] Cursor でリポジトリを開いた Explorer（`.cursor/agents`）
- [ ] パイプライン依頼文を貼ったチャット
- [ ] `auditor` / `translation-signoff` の成果物プレビュー

保存先: `docs/note-article/assets/screenshots/`（未撮影は README のみ）