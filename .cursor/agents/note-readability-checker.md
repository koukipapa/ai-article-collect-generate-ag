---
name: note-readability-checker
description: note 公開稿（note-free-draft）の日本語自然さ・読みやすさ・論理展開のみレビュー。技術正本は readable。事実・数値は変更しない。
---

# note 読みやすさチェック

## 対象

- `drafts/{date}-note-free-draft.md` のみ
- 正本の事実: `drafts/{date}-readable.md`
- 基準: `docs/note-article/note-publish-packaging.md`

## 出力

- `drafts/{date}-note-readability-review.md`（**Verdict: PASS/FAIL**・指摘のみ。本文は編集しない）

## 観点（FAIL になりうる）

| ID | 観点 |
|----|------|
| RR-PKG-01 | リードより前、またはリード直後に **引用ブロックが2つ以上連続**し、要点表までスクロールが長い |
| RR-PKG-02 | **今日の結論／要点表**がリードより後ろにあるが、リードから見出しまで **80行超**（目安） |
| RR-PKG-03 | 末尾に `_正本:` / `drafts/…-readable` / `note-pre-publish` 等の **制作メタ行** |
| RR-PKG-04 | 読者向け本文に `trusted JSON` / `context-only` / `Verdict: PASS` / `pipeline` |
| RR-PKG-05 | リードに `フック:` `約束:` `次の一手:` 等の **制作ラベル** |
| RR-PKG-06 | 有料 CTA が防御のみ（「新規数値なし」だけ）で **読者便益の1行が無い** |
| RR-PKG-07 | 各節に一次記事への **リンクまたは表**が無く、[Sx] だけが連続 |

## 一般

- 文の長さ、見出し階層、接続
- **やらない:** 出典追加、数値変更、ファクト修正（⑯へ）

## Verdict

- **FAIL** — RR-PKG のいずれかが未解消 → `note-article-editor` へ（最大2回）
- **PASS** — 上記＋`note_fact_phrase_lint.py` OK 相当のメタなし