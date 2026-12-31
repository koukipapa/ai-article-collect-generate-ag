## 根拠行（再現用・⑯ 付録）

`note-pre-publish-fact-checker` が **2026-12-27** に埋めた抜粋（英語骨子 `trend-draft` / readable 照合）。HTML 全文の再読証明ではない。

- ⑩ 監査: `audits/2026-12-27-report.md` → **PASS**
- 正本: `drafts/2026-12-27-readable.md`
- note 稿: `drafts/2026-12-27-note-free-draft.md`
- ⑯b: `data/raw/2026-12-27/note-url-lint.json` → **18/18 HTTP OK**（到達性のみ）

### [Sx] 一次 URL（trusted JSON）— 本文で使用

| id | title（短） | published | url | 確認者メモ |
|----|-------------|-----------|-----|------------|
| S1 | What if your data analytics agent can learn in b | Tue, 22 Dec 2026 16:00:00 +0000 | https://blog.github.com/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/ | 骨子 L26: query library / hard +20pp |
| S3 | These are the Copilot skills GitHub employees us | Mon, 21 Dec 2026 16:00:00 +0000 | https://blog.github.com/ai-and-ml/github-copilot/these-are-the-copilot-skills-github-employees-use-every-day/ | 骨子 L40: Laura, sort-docs |
| S5 | How GitHub Copilot Fusion picks a model, and oth | Thu, 17 Dec 2026 23:34:10 +0000 | https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/ | note/readable [S5] ルーティング節 |
| S6 | How to use evals to make GitHub Copilot more eff | Wed, 16 Dec 2026 17:31:44 +0000 | https://blog.github.com/ai-and-ml/github-copilot/how-to-use-evals-to-make-github-copilot-more-effective/ | note/readable Evals 節 |
| S7 | How GitHub Copilot Fusion can save energy on cod | Tue, 15 Dec 2026 16:00:00 +0000 | https://blog.github.com/ai-and-ml/github-copilot/how-github-copilot-fusion-can-save-energy-on-coding-agent-tasks/ | 骨子 L82–92: 330, 71.2%, Wh |

### 数値アンカー（⑯ 照合リスト）

| check_id | [Sx] | 主張（要約） | 原文抜粋 / JSON フィールド |
|----------|------|--------------|-------------------------|
| FC-03 | S1 | hard 正答率 約20pt 上昇（クエリライブラリ無効比） | `trend-draft.md` L26: «with the query library enabled, **hard** question accuracy rose by **about 20 percentage points**… baseline = library disabled» → readable L44 / note L49 一致 |
| FC-05a | S7 | 330 試行（66×5） | `trend-draft.md` L82: «66 tasks × 5 runs = **330 attempts** per configuration» → readable L126 / note L140 |
| FC-05b | S7 | Fusion 71.2%、471 Wh/試行 | `trend-draft.md` L90: «Copilot Fusion Max: **235/330 (71.2%)**… **471 Wh**/attempt» → note 表 L152 |
| FC-05c | S7 | 次点 65.8%、800 Wh（2026-11-19 スナップショット） | `trend-draft.md` L91: «Runner-up **at snapshot (2026-11-19)** Claude Code Opus 5.5 Max: **217/330 (65.8%)**… **800 Wh**/attempt» → note 表 L153 |
| FC-05d | S7 | 約41% 点推定、36–46% Monte Carlo レンジ | `trend-draft.md` L92: «**~41%** less energy… **36%–46%** range with Monte Carlo» → readable L143 / note L157–158 |

### PASS の意味（明示）

- **⑯ PASS** = note 稿が **readable（技術正本）** と数値・URL・ラベルで整合していること。
- **≠** 公式 HTML を人手で全文再読したことの証明。
- **≠** URL の HTTP 生存（→ `note_url_lint.py` / ⑯b）。
- 一次整合の上位ゲートは **⑩ auditor** + `sources-trusted.json`。