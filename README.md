# AI記事収集生成AG

**AI Article Collect & Generate Agent** — **大手AI企業HP・GitHub・Zenn・note** を許可設定の範囲で収集し、**日本語の動向記事**に加え **応用記事を量産**する Cursor プロジェクトです。

- **収集（一気通貫）:** `make scrape` → `config/scrape-targets.yaml`
- **動向:** 従来の **10段パイプライン**（監査 PASS）
- **応用:** 手順 **S1〜S6** — [`docs/08-応用記事一気通貫.md`](docs/08-応用記事一気通貫.md)

> このリポジトリの設計・制作過程は note 記事化用に [`docs/note-article/`](docs/note-article/) に保存しています。  
> **新チャットで改善する場合:** [`docs/HANDOFF-新チャット用.md`](docs/HANDOFF-新チャット用.md) を @ で渡してください。

## ドキュメント

| ドキュメント | 内容 |
|--------------|------|
| [note 用アーカイブ](docs/note-article/README.md) | 制作過程・タイムライン・アウトライン |
| [プロレビュー](docs/00-プロレビュー.md) | 可能か・モデル |
| [エージェント構成](docs/01-エージェント構成案.md) | 8段パイプライン |
| [英語→日本語ゲート](docs/02-英語ソースと翻訳ゲート.md) | 翻訳・技術者・責任レビュー |
| [業務要件](docs/03-業務要件.md) | FR/NFR 正本（プロ5名レビュー v1.1） |
| [記事品質査読](docs/05-記事品質査読仕様.md) | 7段階・5視点・100点基準 |
| [自動パイプライン](docs/06-自動パイプライン.md) | フル実行・CURSOR_API_KEY |
| [**応用記事一気通貫**](docs/08-応用記事一気通貫.md) | HP/GitHub/Zenn/note 収集・応用量産 S1〜S6 |
| [プロトタイプ UI](prototype/README.md) | パイプライン・収集のローカルダッシュボード |

## サブエージェント（本番10 + メタ2）

本番: `news-collector` → `source-trust-rater` → `trend-context-analyst` → `trend-article-writer` → `en-ja-translator` → `ai-tech-specialist` → `translation-reviewer` → `plain-language-editor` → `editor-in-chief` → `auditor`

メタ: `rules-author` / `skills-curator`（記事パイプラインと同ターン禁止）

班長 = メイン Agent。

## クイックスタート

```bash
cd /Users/apple/Projects/ai-article-collect-generate-ag
./scripts/setup_next_steps.sh      # venv + .env 準備（初回）
./scripts/install-desktop-app.sh   # Desktop にアプリ配置
# .env の書き方: docs/setup-env.md
# note 編集・販売: docs/07-note編集販売エージェント.md
# 以降はデスクトップの「AI記事収集生成AG」をダブルクリック

make oneclick         # ワンクリック相当: 全チャネル収集 → 記事生成（要 CURSOR_API_KEY）
make scrape           # 収集のみ（応用量産モード）
make applied-topics   # 応用テーマ最大5件 + スタブ生成
make collect          # 従来: RSS のみ（互換）
```

`docs/01-エージェント構成案.md` の「班長へのコピペ」を Agent チャットへ。

## ライセンス・注意

設計・教育目的の公開。`.env` や APIキーはコミットしない（`.gitignore` 参照）。

## 関連

- サブエージェント入門（文化祭たとえ）: [cursor-subagents-note-course](https://github.com/koukipapa/cursor-subagents-note-course)