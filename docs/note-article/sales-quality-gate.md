# 販売品質ゲート（⑯′・参考）

⑯ ファクトチェックとは **別ファイル・別バッジ**。note 投稿ゲート（⑮⑯ PASS）を置き換えない。

| スクリプト | 役割 |
|------------|------|
| `note_fact_phrase_lint.py` | S7 数値ラベル・制作メモ残り（**ファクト寄り**） |
| `note_sales_scaffold.py` | SQ-01〜05 の機械下書き → `note-sales-quality.md` ひな型 |
| `note-pre-publish-fact-checker` | readable 整合（⑯） |
| `note-sales-quality-reviewer` | 販売・企画の責任レビュー（⑯′） |

## SQ チェックリスト

| ID | 項目 | 合格の目安 |
|----|------|------------|
| SQ-01 | 制作メモ | `フック:` / `約束:` ラベルが公開稿にない |
| SQ-02 | リード | 「はじめに」があり、読者の変化・目的が1段落で分かる |
| SQ-03 | 回遊 | シリーズ第n回 / 次回への導線が1箇所以上 |
| SQ-04 | 有料整合 | `note-paid-outline` と矛盾しない有料・第5回の言及 |
| SQ-05 | 差分価値 | plan/series に競合または独自価値のメモ（1段落以上） |

## 出力形式

```markdown
# note 販売品質 — {date}（⑯′）

## Verdict: **PASS** または **FAIL**

| # | 項目 | 結果 | メモ |
|---|------|------|------|
| SQ-01 | … | PASS/FAIL | … |

## Findings

### SQ-xx（任意）

## 注記

- 本 Verdict は **参考**。⑯ファクト・⑩監査の代替ではない。
```

## UI

- バッジ **「販売品質（参考）」** — ⑯と別色
- `note_publish_ready` は **⑮⑯のみ** で決定（`note_gate_status.py`）