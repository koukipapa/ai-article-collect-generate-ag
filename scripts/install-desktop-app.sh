#!/bin/bash
# Copy macOS .app to ~/Desktop with bundled project path. Creates venv + deps once.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APP_NAME="AI記事収集生成AG.app"
DESKTOP="${HOME}/Desktop"
TEMPLATE="$REPO_ROOT/desktop-app"
TARGET="$DESKTOP/$APP_NAME"

echo "==> Project: $REPO_ROOT"

if [[ ! -d "$TEMPLATE/Contents/MacOS" ]]; then
  echo "desktop-app template missing."
  exit 1
fi
mkdir -p "$TEMPLATE/Contents/Resources"
printf '%s\n' "$REPO_ROOT" >"$TEMPLATE/Contents/Resources/project-root"

echo "==> Python venv + requirements"
if [[ ! -x "$REPO_ROOT/.venv/bin/python3" ]]; then
  python3 -m venv "$REPO_ROOT/.venv"
fi
"$REPO_ROOT/.venv/bin/pip" install -q -r "$REPO_ROOT/requirements.txt"
"$REPO_ROOT/.venv/bin/pip" install -q Pillow 2>/dev/null || true
# ⑱ note.com 下書き（任意だが一気通貫で使う）
if "$REPO_ROOT/.venv/bin/pip" install -q 'playwright>=1.40.0'; then
  export PLAYWRIGHT_BROWSERS_PATH="$REPO_ROOT/.playwright-browsers"
  mkdir -p "$PLAYWRIGHT_BROWSERS_PATH"
  PLAYWRIGHT_BROWSERS_PATH="$PLAYWRIGHT_BROWSERS_PATH" \
    "$REPO_ROOT/.venv/bin/playwright" install chromium 2>/dev/null || true
fi
if "$REPO_ROOT/.venv/bin/python" "$REPO_ROOT/scripts/generate_app_icon.py"; then
  echo "==> App icon generated"
else
  echo "==> App icon skipped (install Pillow: pip install Pillow)"
fi

echo "==> Install to $TARGET"
rm -rf "$TARGET"
mkdir -p "$TARGET/Contents/Resources" "$TARGET/Contents/MacOS"
cp "$TEMPLATE/Contents/Info.plist" "$TARGET/Contents/"
# Bump build so Dock picks up new icon
/usr/bin/plutil -replace CFBundleVersion -string "$(date +%Y%m%d%H%M)" "$TARGET/Contents/Info.plist" 2>/dev/null || true
if [[ -f "$TEMPLATE/Contents/Resources/AppIcon.icns" ]]; then
  cp "$TEMPLATE/Contents/Resources/AppIcon.icns" "$TARGET/Contents/Resources/"
fi
printf '%s\n' "$REPO_ROOT" >"$TARGET/Contents/Resources/project-root"
chmod +x "$REPO_ROOT/desktop-app/Contents/MacOS/launch"
cp "$REPO_ROOT/desktop-app/Contents/MacOS/launch" "$TARGET/Contents/MacOS/launch"
chmod +x "$TARGET/Contents/MacOS/launch"

xattr -cr "$TARGET" 2>/dev/null || true
xattr -d com.apple.quarantine "$TARGET" 2>/dev/null || true
if command -v codesign >/dev/null 2>&1; then
  codesign -s - --force --deep "$TARGET" 2>/dev/null || true
fi
LSREGISTER="/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister"
if [[ -x "$LSREGISTER" ]]; then
  "$LSREGISTER" -f "$TARGET" >/dev/null 2>&1 || true
fi
# 起動できない .png だけがデスクトップにあると混乱するため削除
rm -f "${DESKTOP}/AI記事収集生成AG-icon.png" 2>/dev/null || true

APPS_DIR="${HOME}/Applications"
mkdir -p "$APPS_DIR"
APP_COPY="$APPS_DIR/$APP_NAME"
rm -rf "$APP_COPY"
ditto "$TARGET" "$APP_COPY"
xattr -cr "$APP_COPY" 2>/dev/null || true

README="$DESKTOP/AI記事収集生成AG-使い方.txt"
cat >"$README" <<EOF
【起動】デスクトップの「AI記事収集生成AG.app」をダブルクリック
  → 数秒後、ブラウザでダッシュボードが開きます。

【初回だけ「開けません」と出る場合】
  .app を右クリック →「開く」→ もう一度「開く」

【見当たらないとき】
  Finder → 移動 → ホーム → Applications → 同じ .app

【再インストール】
  cd "$REPO_ROOT"
  ./scripts/install-desktop-app.sh

【ログ】$REPO_ROOT/.prototype/launch.log
【停止】$REPO_ROOT/scripts/stop-prototype.sh
EOF

LAUNCHER_CMD="$DESKTOP/AI記事収集生成AGを開く.command"
cat >"$LAUNCHER_CMD" <<EOF
#!/bin/bash
# デスクトップの .app が見つけにくいとき用（ダブルクリックでブラウザが開きます）
cd "\$(cd "\$(dirname "\$0")" && pwd)" || exit 1
APP="\$PWD/$APP_NAME"
if [[ ! -d "\$APP" ]]; then
  APP="\${HOME}/Applications/$APP_NAME"
fi
if [[ ! -d "\$APP" ]]; then
  osascript -e 'display alert "AI記事収集生成AG" message "アプリが見つかりません。ターミナルで install-desktop-app.sh を実行してください。"'
  exit 1
fi
exec "\$APP/Contents/MacOS/launch"
EOF
chmod +x "$LAUNCHER_CMD"

# Finder でインストール先を選択表示（ファイルが多いデスクトップでも目視できるように）
if [[ -d "$TARGET" ]]; then
  /usr/bin/open -R "$TARGET" 2>/dev/null || true
  /usr/bin/osascript -e 'tell application "Finder" to activate' 2>/dev/null || true
fi

echo ""
echo "Done. Installed:"
echo "  Desktop: $TARGET"
echo "  Launcher (目立つ): $LAUNCHER_CMD"
echo "  Applications: $APP_COPY"
echo "  Readme: $README"
echo "Double-click the .app OR 「AI記事収集生成AGを開く.command」 on Desktop."
echo "Optional auto pipeline: cp config/env.example .env and set CURSOR_API_KEY"
echo "Log: $REPO_ROOT/.prototype/server.log"
echo "Stop: $REPO_ROOT/scripts/stop-prototype.sh"