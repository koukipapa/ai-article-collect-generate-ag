#!/bin/bash
set -euo pipefail
PNG="$HOME/Desktop/note-echo-tonari-eyecatch-ep2-qubot-1280x670.png"
open "https://editor.note.com/notes/nb20fcbcf83ad/edit/"
osascript <<APPLE
set f to POSIX file "$PNG"
set the clipboard to (read f as «class PNGf»)
display dialog "第2回の編集画面を開きました（画像はクリップボードにコピー済み）。

【見出し画像へ移す手順】
1. タイトル「エージェントに…」の上にある灰色の＋（丸いアイコン）だけをクリック
   ※本文の大きい画像や「＋」ブロックは押さない
2. ファイル選択が出たら Desktop の ep2 PNG を選ぶ
   またはそのまま ⌘V で貼り付け
3. 本文に残っている同じインフォグラフィックをクリック → Delete で削除
4. 右上「一時保存」→「公開に進む」で更新

※うまくいかないとき: Chrome の [表示]→[デベロッパー]→「Apple Events からの JavaScript を許可」" buttons {"OK"} default button "OK" with title "note 第2回"
APPLE