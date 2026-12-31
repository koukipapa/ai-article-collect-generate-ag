# GitHub 公式ブログ：Qubot・Skills・Evals・Copilot Fusion（2026-12-27 翻訳稿）

## 出典の限界

本稿が引用する一次情報は GitHub 公式ブログ [S1][S3][S5][S6][S7] に限定する。いずれも同一ベンダー（GitHub／Microsoft）の発表であり、**独立した第三者によるベンチマーク・オフライン評価の再現検証は行わない**。公開日は trusted JSON に基づき **2026-12-15〜2026-12-22** であり、本収集日（2026-12-27）の新規発表ではない。

## 出典 ID の説明

当日許可 primary は S1–S16 など複数あるが、本稿は **Copilot／社内エージェント関連 5 件**（S1・S3・S5・S6・S7）のみ採用。S2（Git 2.98）・S4（CodeQL）・S8（セキュリティインシデント）・OpenAI 系 S9–S16 は **別テーマ**のため本文では未引用。

## リード

**公式の要点:** 2026年12月中旬、GitHub は Qubot（社内分析エージェント）[S1]、従業員の Copilot Skills [S3]、Evals ガイド [S6]、Copilot Day の Fusion FAQ [S5]、Terminal-Bench 4.1 における Fusion の **推定**エネルギー分析 [S7] について **別々の** 記事を公開した。

**編集部の整理:** 引用した原文の範囲では、これらを **一つの統合製品ロードマップ**や単一の「エージェントスタック」として説明する記述はない。

---

## 1. 社内分析エージェント Qubot — [S1]

**Key quote:** “This is our first step toward a self-improving agent.” [S1]

**公式の要点**

- **Qubot** は、GitHub が社内データウェアハウス向けに構築した **Copilot 連携の社内**分析エージェントである [S1]。
- **ユーザー対応とは別スケジュール**の 2 つの学習ループ：夜間のクエリ履歴ライブラリ自動化、週次のセッションログ分析（skills・エージェント指示・データカタログ改善の PR）[S1]。
- 蓄積する知識は actionable／generalizable／non-obvious の原則を満たすものに限る [S1]。
- オフライン評価：クエリライブラリ有効時、**hard** 設問の正答率が **約 20 ポイント上昇**、応答時間は **有意な増加なし**（easy／medium／hard スイート、無効時をベースライン）[S1]。

**編集部の整理:** [S1] が説明するのはライブラリ・セッションログ・PR による改善であり、**基盤モデルの fine-tuning には触れていない**。一般ユーザーが同一機能をそのまま利用できるとは記載されていない。

出典: [S1] https://blog.github.com/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/

---

## 2. Copilot Skills（従業員の実践）— [S3]

**Key quote:** “Five GitHub employees share how they work, what they automate, and how you can build a skill of your own.” [S3]

**公式の要点**

- **Skill** は `SKILL.md` を含むフォルダで、Copilot にいつ・どうタスクを実行するかを指示する [S3]。
- 従業員事例（例: Laura のドキュメント検索・表示ほか）と、別枠の **sort-docs** チュートリアル [S3]。
- 個人 `~/.copilot/skills/`、プロジェクト共有 `.github/skills/`、非公開 repo の `skills/<name>/` を個人フォルダへコピーするチーム配布例 [S3]。

**編集部の整理:** Qubot [S1] や Evals [S6] と **同一システムと明記されているわけではない** [S3]。

出典: [S3] https://blog.github.com/ai-and-ml/github-copilot/these-are-the-copilot-skills-github-employees-use-every-day/

---

## 3. Evals ガイド — [S6]

**Key quote:** “This step-by-step guide will help you make and improve the skills you use every day.” [S6]

**公式の要点**

- Evals でスキルの反復タスクを検証。ジョブ定義→スキル→eval→改善→再実行→任意でモデル比較 [S6]。
- **Copilot AI クレジット**を消費。デフォルトでは承認なしに実行しない [S6]。

**編集部の整理:** Skills [S3] の改善手法として読めるが、Qubot [S1] との連携は [S6] では断定しない。

出典: [S6] https://blog.github.com/ai-and-ml/github-copilot/how-to-use-evals-to-make-github-copilot-more-effective/

---

## 4. Copilot Fusion のモデル選択（Copilot Day FAQ）— [S5]

**Key quote:** Copilot Day で寄せられた主な質問への回答記事 [S5]。

**公式の要点**

- リクエストごとにタスク要件、**effort** レベルの品質基準、モデルの健全性・利用可能性でルーティング [S5]。
- **Single**（大半のリクエスト）、**Cascade**（下書き＋判定／エスカレート）、**Critique**（下書き＋並列レビュー、レビュアーは下書きを編集しない）[S5]。
- 利用可能モデルはプランと組織ポリシーの許可範囲 [S5]。
- RSS スニペットの “fine-tuning code reviews” は **コードレビュー挙動の調整**の文脈であり、**モデルの fine-tuning を意味しない**（FAQ 本文）[S5]。

出典: [S5] https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/

---

## 5. Terminal-Bench 4.1 の推定エネルギー — [S7]

**公式の要点（条件）**

| 項目 | 内容 [S7] |
|------|-----------|
| ベンチ | Terminal-Bench 4.1 |
| 試行 | 66 タスク×5 回＝**330 試行**／構成（失敗含む平均） |
| リーダーボード | **2026-11-19** スナップショット |
| エネルギー | トークンからの **推定** Wh／試行＋**PUE**（実測テレメトリではない） |
| 閉源モデル | オープンウェイトへの対応づけを含む |

**公式の要点（結果・いずれも推定）**

- Copilot Fusion Max: 235/330（71.2%）、$6.02、**471 Wh**/試行 [S7]。
- **分析時点（2026-11-19）の次点** Claude Code Opus 5.5 Max: 217/330（65.8%）、$14.30、**800 Wh**/試行 [S7]。
- その次点比で Fusion の試行あたり推定エネルギーは **約 41% 少ない**（点推定）。次点を 800 Wh 固定した Monte Carlo で **36%–46%** レンジ [S7]。
- 最高スコアのオープンウェイト例: Kimi K3.1 Pro 197/330（59.7%）、258 Wh、$3.29 [S7]。

出典: [S7] https://blog.github.com/ai-and-ml/github-copilot/how-github-copilot-fusion-can-save-energy-on-coding-agent-tasks/

---

## ソース一覧（URL）

| id | タイトル | URL | 言語 |
|----|----------|-----|------|
| S1 | What if your data analytics agent can learn in between requests? | https://blog.github.com/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/ | EN |
| S3 | These are the Copilot skills GitHub employees use every day | https://blog.github.com/ai-and-ml/github-copilot/these-are-the-copilot-skills-github-employees-use-every-day/ | EN |
| S5 | How GitHub Copilot Fusion picks a model… | https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/ | EN |
| S6 | How to use evals to make GitHub Copilot more effective | https://blog.github.com/ai-and-ml/github-copilot/how-to-use-evals-to-make-github-copilot-more-effective/ | EN |
| S7 | How GitHub Copilot Fusion can save energy on coding agent tasks | https://blog.github.com/ai-and-ml/github-copilot/how-github-copilot-fusion-can-save-energy-on-coding-agent-tasks/ | EN |