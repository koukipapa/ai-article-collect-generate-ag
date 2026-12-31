# `.env` の設定手順（CURSOR_API_KEY）

## 1. ファイルを作る

プロジェクト直下に **`.env`** を置きます（1ファイルだけ・Git には載りません）。

**Cursor / VS Code で:**

1. 左の Explorer で `ai-article-collect-generate-ag` を開く  
2. ルートに **新規ファイル** → 名前を **`.env`**（先頭のドットを含む）  
3. 中身を下記「テンプレート」にする  

**ターミナルで:**

```bash
cd /Users/apple/Projects/ai-article-collect-generate-ag
cp config/env.example .env
cursor .env   # または: open -e .env
```

## 2. API キーを取得する

1. ブラウザで [Cursor Dashboard → Integrations](https://cursor.com/dashboard/integrations) を開く（Cursor アカウントでログイン）  
2. **User API Keys**（ユーザー API キー）の欄で **Create** / 新規作成  
3. 表示されたキーをコピー（**`cursor_` で始まる文字列**。再表示できないので必ずここでコピー）

## 3. `.env` に書く

テンプレート:

```env
CURSOR_API_KEY=ここに貼り付け
```

**例（あなたのキーに置き換え）:**

```env
CURSOR_API_KEY=cursor_abc123...
```

- `=` の前後に **スペースを入れない**  
- **引用符 `"` は不要**  
- 行末に余計な文字や日本語を入れない  
- `#` で始まる行はコメント（無視される）

保存したら **デスクトップアプリを一度終了**し、開き直す。

## 4. 動作確認

アプリ画面で:

- 上部 **「自動実行（API）」** が **「API 設定済」** になる  
- **▶ 今日のフル実行** を押す → 数分〜動き、ステップが緑になる  

うまくいかないとき:

```bash
./scripts/stop-prototype.sh
open ~/Desktop/AI記事収集生成AG.app
```

## 5. venv（推奨）

```bash
./scripts/setup_next_steps.sh
```

グローバル Python の gradio 警告を避け、`.venv` にだけ依存を入れます。