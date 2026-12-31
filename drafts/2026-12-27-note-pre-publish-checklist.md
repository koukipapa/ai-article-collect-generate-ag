# note 公開前ファクトチェック — 2026-12-27（⑯・92点指摘反映）

対象: `drafts/2026-12-27-note-free-draft.md`（改訂稿）  
正本: `drafts/2026-12-27-readable.md`  
前提: `audits/2026-12-27-report.md` **Verdict: PASS**  
⑮: `drafts/2026-12-27-note-readability-review.md` **Verdict: PASS**（外部88点・文体微調整後）  
⑯b: `data/raw/2026-12-27/note-url-lint.json` — **18/18 HTTP OK**（任意・到達性のみ）  
実施: `note-pre-publish-fact-checker`（**note 本文は未編集**）

## Verdict: **PASS**

note 無料稿は **readable の事実・数値・URL の範囲内**です。チェック表と根拠付録を更新済み。公開前の内部ゲート（⑮⑯）を満たします。

**PASS の意味:** note ≡ readable の整合のみ。一次 HTML 全文の再証明ではない（根拠抜粋は英語骨子 `trend-draft` 行参照）。

---

## チェックリスト

| # | 項目 | 結果 | 根拠（[Sx] + 参照） |
|---|------|------|---------------------|
| FC-01 | [S1][S3][S5][S6][S7] URL（本文・ソース一覧） | **PASS** | readable 末尾ソース一覧と note 末尾一致；trusted JSON `primary[].url` |
| FC-02 | 公開日（表） | **PASS** | readable L24–28 表＝note 冒頭表 |
| FC-03 | S1（20pt・ライブラリ無効比・fine-tuning 整理） | **PASS** | [S1] `trend-draft` L26；note L49・readable L44 |
| FC-04 | S3（Laura / sort-docs 分離・配置パス） | **PASS** | [S3] `trend-draft` L40；note L70＝readable L60 |
| FC-05 | S7（330・71.2%・471/800 Wh・次点日・41% 点推定・36–46%） | **PASS** | [S7] `trend-draft` L82–92；note §ベンチ表＝readable L126–143 |
| FC-06 | 推定／補助照合／独立再現なし | **PASS** | note L133, L165–168；readable L142–154 |
| FC-07 | 学習ループ ≠ モデル再学習 | **PASS** | note Qubot 節＝readable 同節（fine-tuning 整理） |
| FC-08 | 製品混同防止 | **PASS** | note リード＝readable「別投稿・統合ロードマップと言わない」 |
| FC-09 | 「班長」・独立検証済みの暗示 | **PASS** — なし | note 全文 grep 該当なし；「独立検証 **未実施**」は readable どおり維持 |
| FC-10 | readable にない新規数値・新規一次 URL | **PASS** — なし | 主要数値は上記アンカー内のみ |
| FC-11 | 比較表「従来手法」文言 | **PASS** | FP-001 解消済み（⑮参照） |
| FC-12 | S7「いずれも推定」一括ラベル | **PASS** | 外部照合指摘 → 試行結果/推定に分離；`note_fact_phrase_lint.py` OK |
| FC-13 | 制作メモ（フック/約束/次の一手） | **PASS** | 冒頭を公開用散文に差し替え |
| FC-14 | S7 コスト vs Wh の性質分離 | **PASS** | 92点指摘：コスト＝試行平均報告、Wh＝モデル推定 |
| FC-15 | 公開日レンジ（中旬〜下旬） | **PASS** | 12/15–22 と本文表の整合 |

---

## Findings

（none open）

---

## 注記（ファクト以外・任意）

- L133「ベンチ average」は英語混在。**意味は readable の「試行平均」と同等**（⑮任意改善 RR-N1）。ファクト FAIL ではない。

---

## 公開フロー

| 段階 | 状態 |
|------|------|
| パイプライン readable + 監査 | PASS（済） |
| ⑮ 読みやすさ | **PASS** |
| ⑯ ファクト + 根拠行 | **PASS** |
| note 投稿（人間） | **実施可** — 本チェックリストは販売力・note PV を保証しない |

ダッシュボードで **「状態を更新」** → **note 投稿: ⑮⑯ PASS** 表示を確認してから投稿してください（≠ 一次 HTML 全文の再証明）。

---

## 根拠行（再現用・⑯ 付録）

`drafts/2026-12-27-note-fc-evidence.md` と同期。抜粋の正本はパイプライン英語骨子 `drafts/2026-12-27-trend-draft.md`（許可ソース由来）。

- ⑩ 監査: `audits/2026-12-27-report.md` → **PASS**
- 正本: `drafts/2026-12-27-readable.md`
- note 稿: `drafts/2026-12-27-note-free-draft.md`
- ⑯b: `data/raw/2026-12-27/note-url-lint.json` → **18/18 HTTP OK**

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
| FC-05c | S7 | 次点 65.8%、800 Wh（2026-11-19 スナップショット） | `trend-draft.md` L91: «Runner-up **at snapshot (2026-11-19)** … **217/330 (65.8%)**… **800 Wh**/attempt» → note 表 L153 |
| FC-05d | S7 | 約41% 点推定、36–46% Monte Carlo レンジ | `trend-draft.md` L92: «**~41%** less energy… **36%–46%** range with Monte Carlo» → readable L143 / note L157–158 |

### PASS の意味（明示）

- **⑯ PASS** = note 稿が **readable（技術正本）** と数値・URL・ラベルで整合していること。
- **≠** 公式 HTML を人手で全文再読したことの証明。
- **≠** URL の HTTP 生存（→ `note_url_lint.py` / ⑯b）。
- 一次整合の上位ゲートは **⑩ auditor** + `sources-trusted.json`。