#!/bin/bash
# フル自動パイプラインの初回セットアップ
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_ROOT"

if [[ ! -f .env ]]; then
  cp config/env.example .env
  echo "Created .env from config/env.example"
fi

if [[ ! -x .venv/bin/python3 ]]; then
  python3 -m venv .venv
fi
.venv/bin/pip install -q -r requirements.txt

echo ""
echo "=== 次にやること ==="
echo "1. .env を開き CURSOR_API_KEY= の右に API キーを貼る"
echo "   取得: https://cursor.com/dashboard/integrations → User API Keys"
echo "2. デスクトップの「AI記事収集生成AG」を開く（または make prototype）"
echo "3. ブラウザで Cmd+Shift+R → 「▶ 今日のフル実行」"
echo ""
echo "Opening .env in Cursor/テキストエディタ..."
if command -v cursor >/dev/null 2>&1; then
  cursor "$REPO_ROOT/.env" 2>/dev/null || open -e "$REPO_ROOT/.env"
else
  open -e "$REPO_ROOT/.env"
fi