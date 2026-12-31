#!/bin/bash
set -euo pipefail
PNG="$HOME/Desktop/note-echo-tonari-eyecatch-1280x670.png"
open "https://editor.note.com/notes/nfc7c5787223b/edit/"
osascript <<APPLE
set f to POSIX file "$PNG"
set the clipboard to (read f as «class PNGf»)
display dialog "第1回の編集画面を開きました（画像はクリップボードにコピー済み）。

1. タイトル上の灰色の＋（見出し画像）をクリック
2. ⌘V で貼り付け、または Desktop の ep1 PNG を選択
3. 本文に同じ画像があれば削除
4. 「一時保存」→「公開に進む」で更新" buttons {"OK"} default button "OK" with title "note 第1回"
APPLE