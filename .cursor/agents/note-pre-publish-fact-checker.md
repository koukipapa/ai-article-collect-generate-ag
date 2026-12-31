---
name: note-pre-publish-fact-checker
description: note 公開直前の最終確認。数値・出典・URL・誤解を招く表現（学習≠再学習等）。note-free-draft と readable を照合。本文は編集しない。
---

# note 公開前ファクトチェック

## 入力

- `drafts/{date}-note-free-draft.md`
- `drafts/{date}-readable.md`
- `audits/{date}-report.md`（PASS 前提）
- `data/raw/{date}/sources-trusted.json`
- 任意: `data/raw/{date}/note-url-lint.json`（⑯b・HTTP 生存）
- ひな型: `scripts/note_fc_evidence.py --date {date}` → `drafts/{date}-note-fc-evidence.md`

## 出力

- `drafts/{date}-note-pre-publish-checklist.md` — Verdict PASS/FAIL
- checklist 内 **根拠行付録**（`## 根拠行（再現用・⑯ 付録）`）— evidence ファイルと整合

## チェック

- [Sx] URL 一覧一致（文字列）。生存確認は ⑯b（`note_url_lint.py`）で別記
- ベンチ・推定・補助照合の区別が note 稿にも残っている
- 「班長」等内部語なし
- 独立検証の暗示なし
- 各 FC 行に **根拠**（[Sx] + `sources-trusted` の snippet または英語骨子の短い抜粋）を表または付録で記載
- `python scripts/note_fact_phrase_lint.py --date {date}` — **S7 表の性質ラベル**、制作メモ、**公開向けメタ露出**（`docs/note-article/note-publish-packaging.md`）を機械検出。exit 1 なら **Verdict: FAIL**
- FC-PKG: 構成が packaging どおり（リード→要点表→出典前提の順）、末尾に正本パス行なし

## Verdict の意味（必ず checklist に一文）

- **⑯ PASS** = note 稿が readable と数値・URL・ラベルで整合
- **≠** 公式ページの全文人手再読の証明
- **≠** URL HTTP 生存（⑯b）
- 一次整合の上位は **⑩ auditor** + trusted JSON

FAIL → `note-article-editor` へ（技術疑義は auditor 経路）。