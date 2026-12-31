# プロトタイプ UI

ローカルダッシュボード。 **収集スクリプト** と **日次パイプライン成果物** の有無を一望します。記事の執筆・翻訳は Cursor の班長チャット側（サブエージェント）のままです。

## 起動

### フル自動実行（▶ 今日のフル実行）

1. `cp config/env.example .env` に `CURSOR_API_KEY` を記入  
2. `pip install -r requirements.txt`  
3. UI の **▶ 今日のフル実行** — ③〜⑩ まで SDK が班長として実行（数分〜）  
詳細: [`docs/06-自動パイプライン.md`](../docs/06-自動パイプライン.md)

### デスクトップアプリ（推奨・ターミナル不要）

初回だけ:

```bash
cd /Users/apple/Projects/ai-article-collect-generate-ag
chmod +x scripts/install-desktop-app.sh
./scripts/install-desktop-app.sh
```

デスクトップの **「AI記事収集生成AG」** をダブルクリック → 裏で `serve.py` が起動し、ブラウザが開きます。  
2回目以降は起動中ならブラウザだけ開きます。停止は `scripts/stop-prototype.sh`。

### ターミナルから

```bash
make prototype
```

**重要:** `http://127.0.0.1:xxxx` はターミナルまたは `.prototype/runtime.json` の port を参照。`file://` 直開きは不可。

## できること

| 操作 | 説明 |
|------|------|
| **RSS 収集を実行** | `scripts/collect.py` を POST 起動し `data/raw/YYYY-MM-DD/sources.json` を生成 |
| **状態を更新** | 10段それぞれの期待ファイルの存在をチェック |
| **公開ゲート** | `translation-signoff`・`editorial-integrity`・`auditor` がすべて PASS か簡易表示 |
| **査読レポート** | 信頼スコア・事実/数値/第三者・3軸評価（`docs/05` 準拠） |

## 構成

- `serve.py` — 静的配信 + `/api/status` + `/api/quality/report` + `/api/collect`
- `scripts/quality_review_report.py` — 査読 JSON の正本ロジック
- `index.html` / `styles.css` / `app.js` — フロント（依存なし）

## 次の一手（本番化）

- CI: `.github/workflows/daily.yml` で収集のみ自動化済み
- 記事バッチ: `docs/01-エージェント構成案.md` の班長コピペを Cloud Agent / 手動で実行