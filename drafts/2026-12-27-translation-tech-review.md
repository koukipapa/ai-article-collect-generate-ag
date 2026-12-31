# Translation tech review — 2026-12-27（手順6）

**Specialist verdict:** PASS（混同・モーダル・数値表現に致命的不整合なし）

## Term table

| EN (source) | JA (draft) | Verdict |
|-------------|------------|---------|
| self-improving agent | 自己改善型エージェント（への第一歩） | OK |
| learning loops | 学習ループ | OK |
| fine-tuning code reviews | コードレビュー挙動の調整（モデル fine-tuning ではない） | OK |
| Single / Cascade / Critique | Single／Cascade／Critique | OK |
| runner-up | 次点（の構成） | OK |
| estimated … per attempt | 1 試行あたりの推定 | OK |
| effort level | effort レベル | OK |
| Copilot AI credits | Copilot AI クレジット | OK |
| agent stack | （未使用・統合叙述回避） | OK |

## TRM findings

- TRM-001: 「エージェントスタック」等の横断製品名 → **ja-draft で未使用**（ML 混同防止 OK）。
- TRM-002: Qubot の「学習」→ **モデル再学習ではない**旨を編集部の整理で明示（S1 本文と一致）。
- TRM-003: S7 の 41% → **次点との推定比**であることを日本語でも維持（OK）。
- TRM-004: “first step toward a self-improving **agent**” vs RSS “analytics **agent**” → 引用は本文 “self-improving agent” に合わせ済み（OK）。

## Specialist note to translation-reviewer

- S5 の fine-tuning 誤訳リスクは ja-draft §4 で封じ込め済み。PASS 推奨。
- S7 数値は条件表付き；readable 層で平易化しても Wh／推定ラベルを落とさないこと。
- 製品分離（Qubot ≠ Skills ≠ Evals ≠ Fusion）は見出し・整理文で維持。