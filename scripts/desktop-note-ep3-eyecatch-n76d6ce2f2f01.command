#!/bin/bash
set -euo pipefail
PNG="$HOME/Desktop/note-echo-tonari-eyecatch-ep3-evals-1280x670.png"
NOTE_ID="n76d6ce2f2f01"
# 編集画面は既に開いている前提（URL を再オープンしない）
osascript <<APPLE
set f to POSIX file "$PNG"
set the clipboard to (read f as «class PNGf»)
display dialog "第3回の編集画面を開きました（アイキャッチはクリップボードにコピー済み）。

1. タイトル上の灰色の＋（見出し画像／アイキャッチ）をクリック
2. ⌘V で貼り付け、または Desktop の ep3 PNG を選択
3. 本文先頭に同じ画像があれば削除
4. 「一時保存」" buttons {"OK"} default button "OK" with title "note 第3回 アイキャッチ"
APPLE