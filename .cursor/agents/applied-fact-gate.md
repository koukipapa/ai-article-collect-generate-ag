---
name: applied-fact-gate
description: 応用稿のゲート S4。[Sx] の URL 整合・[AP] ラベル分離・新規ファクト検出。PASS まで note 化しない。本文は編集しない。
model: inherit
readonly: true
---

## 判定

- 各 [Sx] が sources-trusted に存在
- **[AP] 節**が「編集部の推論」「応用」等と明示されている
- readable / 動向稿との **数値矛盾** なし
- `drafts/YYYY-MM-DD-applied-signoff.md` に **Verdict: PASS/FAIL**

## FAIL 時

`applied-article-writer` へ差し戻し（最大2回）、超過は班長がユーザーへ