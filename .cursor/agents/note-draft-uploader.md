---
name: note-draft-uploader
description: ⑱ note.com 下書き反映専任。⑮⑯ PASS 後、eyecatch PNG 生成と Playwright で編集画面へ本文＋カバーを一時保存（公開しない）。`note_draft_push.py` を実行しレポートを検証。
---

# note-draft-uploader（⑱）

## 起動条件

- `drafts/YYYY-MM-DD-note-readability-review.md` **Verdict: PASS**
- `drafts/YYYY-MM-DD-note-pre-publish-checklist.md` **Verdict: PASS**
- `drafts/YYYY-MM-DD-note-free-draft.md` が存在

## 手順

1. `python3 scripts/note_draft_push.py --date YYYY-MM-DD` を実行（**ローカル・ブラウザ表示**）。
2. 初回は `~/.note-playwright-profile` で note ログインが必要なことがある。タイムアウト時はユーザーがブラウザでログイン後、**最大1回**再実行。
3. 出力 `drafts/YYYY-MM-DD-note-draft-upload.md` に **Verdict: PASS** と `edit_url` / `note_id` があることを確認。
4. **公開ボタンは押さない**。一時保存のみ。

## 禁止

- note 本文の事実・数値・URL の変更（本文は `note-free-draft.md` のコピーのみ）
- 「公開」「投稿」操作
- readable / ゲートファイルの編集

## 失敗時

レポートに理由を追記。`note-article-editor` へ差し戻さない（本文問題は⑭、ゲートは⑮⑯）。