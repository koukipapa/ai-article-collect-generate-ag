# 【2026年12月】GitHub公式5本を読む：Qubot・Skills・Evals・Fusionルーティング

**シリーズ第1回**｜AIエージェントはどう進化するのか — GitHub Copilot 公式記事から読む

---

## はじめに

AIエージェントの性能は、使うモデルだけで決まるのでしょうか。**「最強モデルを1つ選べば勝ち」**だけでは、**12月中旬から下旬にかけて** GitHub が公開した Copilot／エージェント関連の話を説明しきれません。本稿では公式ブログ **5本** を取り上げ、それぞれが扱う **機能・社内事例・技術分析** を混同せず、数値と条件を確認しながら読み解きます。なお、これらは **それぞれ異なるテーマの投稿**です。**GitHub が一つの統合ロードマップとして発表したものとは扱わず**、各記事の内容を個別に整理します。**第2回**では Qubot の「学習ループ」（モデル再学習との違い）に掘り下げる予定です。

---

> **出典の限界（必読）**  
> 本文は **GitHub 公式ブログ**（一次情報）を根拠にします。[GitHub公式 — Qubot（S1）](https://blog.github.com/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/)、[Skills（S3）](https://blog.github.com/ai-and-ml/github-copilot/these-are-the-copilot-skills-github-employees-use-every-day/)、[Copilot Day FAQ／Fusion（S5）](https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/)、[Evals（S6）](https://blog.github.com/ai-and-ml/github-copilot/how-to-use-evals-to-make-github-copilot-more-effective/)、[エネルギー分析（S7）](https://blog.github.com/ai-and-ml/github-copilot/how-github-copilot-fusion-can-save-energy-on-coding-agent-tasks/)。企業発表としては信頼できますが、**独立した第三者再現は本稿では行いません**。[S7] については **外部公開ベンチマークデータとの補助照合**（後述）を行います。数値・比較は原文の条件に縛られます。

> **なぜこの5本か**  
> 今回は、GitHub が **12月15日〜22日**に公開した記事のうち、**AIエージェントの運用・改善・評価・ルーティング**に関係する **5本** を選びました。

---

## この記事の結論（要点表）

※下表5本は **原文確認済み**（編集部が 2026-12-27 に各 URL を照合）。

2026年12月中旬から下旬にかけて、GitHub は Copilot とエージェント関連について、**テーマの異なる複数の投稿**を公開しました（採用5本は **12月15日〜22日**）。**それぞれ異なるテーマの投稿であり、本稿では GitHub が一つの統合ロードマップとして発表したものとは扱わず、引用した各記事の内容を個別に整理します**。

| テーマ | 出典 | 公開日（原文） |
|--------|------|----------------|
| 社内分析エージェント Qubot | [S1](https://blog.github.com/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/) | 2026-12-22 |
| 社員の Copilot Skills | [S3](https://blog.github.com/ai-and-ml/github-copilot/these-are-the-copilot-skills-github-employees-use-every-day/) | 2026-12-21 |
| Copilot Day FAQ（Fusion のルーティングほか） | [S5](https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/) | 2026-12-17 |
| Copilot Evals ガイド | [S6](https://blog.github.com/ai-and-ml/github-copilot/how-to-use-evals-to-make-github-copilot-more-effective/) | 2026-12-16 |
| Fusion のエネルギー推定分析 | [S7](https://blog.github.com/ai-and-ml/github-copilot/how-github-copilot-fusion-can-save-energy-on-coding-agent-tasks/) | 2026-12-15 |

**編集部の整理（解釈）**  
「手順・評価・モデル使い分けでエージェント運用を厚くする」方向は、各記事を並べて読むと感じられるかもしれません（**編集部の推論**）。  
**Qubot にも skills／カタログ改善の自動化はあるが、S3・S6 の一般向け Copilot Skills／Evals ガイドと同一製品であるとは書かれていない**（社内事例と顧客向け記事の区別）[S1][S3][S6]。

---

## ① Qubot：リクエストの合間に「学習ループ」

※本節: 原文確認済み [S1]  
**一次記事:** [GitHub公式 — Qubot（S1）](https://blog.github.com/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/)

- **Qubot** は、GitHub が社内データウェアハウス向けに構築した **Copilot 連携の分析エージェント** である [S1]。
- **ユーザー対応とは別スケジュール**の **2 つの学習ループ**：夜間のクエリ履歴ライブラリ、週次のセッションログ分析（skills・エージェント指示・データカタログ改善の **PR**（プルリクエスト）提案）[S1]。
- 効果検証は **オフライン評価フレームワーク**上で実施。**クエリライブラリを無効にした場合と比べ**、ライブラリ有効時は **easy / medium / hard** のテストスイートのうち **hard の正答率が約 20 ポイント上昇**、応答時間は **有意な増加なし** と報告 [S1]。
- **問題数・具体的な評価基準の定義**（hard の内訳件数など）：**原文の範囲では記載なし** [S1]。

**編集部の整理:** 原文が説明しているのは、過去のクエリから検索可能な知識ライブラリをつくり、セッションログから改善候補を抽出して、**エージェントが参照する情報・skills・指示・データカタログ** を PR 経由で直す仕組みである [S1]。

**編集部の整理（続き）:** **基盤モデルの再学習（fine-tuning）については触れていない**（ここでの「学習」は上記の運用改善として読む）。一般ユーザーが同じ機能をそのまま使えるとは書かれていない。社内運用の事例として読む [S1]。

**仕事への一言（編集部の推論）**  
社内で「毎週同じ形式の分析クエリ」が1つあるなら、プロンプト全文ではなく **再利用クエリ＋期待する出力例** をライブラリ行に1件追加し、改善は PR で回す、と設計を切る。（顧客向け製品機能かは原文で断定しない。）

[S1] https://blog.github.com/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/

**→ シリーズ第2回:** エージェントに「学習ループ」を組み込む — Qubot から学ぶ（詳細は次回）

---

## ② Skills：手順を `SKILL.md` で資産化

※本節: 原文確認済み [S3]  
**一次記事:** [GitHub公式 — Copilot Skills（S3）](https://blog.github.com/ai-and-ml/github-copilot/these-are-the-copilot-skills-github-employees-use-every-day/)

- **Skill** は `SKILL.md` を含むフォルダで、Copilot に **いつ・どうタスクをするか** を指示する仕組み。PR で共有・改善できる [S3]。
- 記事では従業員の具体例（例: Laura による確認用ドキュメントの検索・表示、契約チェック、キャプション焼き込み、フォローアップ下書き、SLO 比較など）と、別枠の **sort-docs** チュートリアル（文書のパス分類）を紹介 [S3]。
- 個人用は `~/.copilot/skills/`。プロジェクトで共有する場合はリポジトリの `.github/skills/`。チームでまとめて配布する例として、非公開リポジトリに `skills/<name>/` を置き、各自が個人用フォルダへコピーする手順も説明 [S3]。

**編集部の整理:** Qubot（[S1]）や Evals（[S6]）と **同一システムと明記されているわけではない** [S3]。

**仕事への一言（編集部の推論）**  
例：毎週の報告書作成なら、入力例・期待する出力・例外時の扱いを **SKILL.md** に1本化し、`.github/skills/` または個人用 `~/.copilot/skills/` に置く（README の長文手順より差分管理しやすい）。

[S3] https://blog.github.com/ai-and-ml/github-copilot/these-are-the-copilot-skills-github-employees-use-every-day/

---

## ③ Evals：スキルの「期待値」をコード化

※本節: 原文確認済み [S6]  
**一次記事:** [GitHub公式 — Copilot Evals（S6）](https://blog.github.com/ai-and-ml/github-copilot/how-to-use-evals-to-make-github-copilot-more-effective/)

- **Eval**（評価）はスキルが繰り返しタスクで期待どおり動くかを検証する仕組み。GitHub Copilot Evals（チャット／Canvas）で **stimuli**（入力例の集合）と **graders**（期待を判定するルール）を定義する流れを段階的に解説 [S6]。
- 手順の骨子：ジョブ定義 → 空の skill 作成 → eval 作成 → skill 改善 → 複数回実行で再現性確認 → 任意でモデル比較 [S6]。
- 実行は **Copilot AI クレジット**を消費。デフォルトでは承認なしに実行しない旨を記載 [S6]。

**編集部の整理:** Skills（[S3]）の改善手法として読めるが、Qubot との連携は [S6] の範囲では断定しない [S6]。

**仕事への一言（編集部の推論）**  
Skill を1つ決めたら、正常系・境界・誤回答の **stimuli を3件**書き、grader で「合格ライン」を固定してからチームに共有する（Skill だけ作って終わりにしない最小の回帰テスト）。

[S6] https://blog.github.com/ai-and-ml/github-copilot/how-to-use-evals-to-make-github-copilot-more-effective/

**→ シリーズ第3回:** AIエージェントの品質をどう評価するか — Evals の考え方

---

## ④ Fusion：1モデル固定からルーティングへ

※本節: 原文確認済み [S5]  
**一次記事:** [GitHub公式 — Copilot Day FAQ／Fusion ルーティング（S5）](https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/)

リクエストごとに、タスクの要件（推論・コード生成・デバッグ・ツール利用など）、選択した **effort レベル** の品質基準、各モデルの **リアルタイムの健全性・利用可能性** を踏まえてルーティングする [S5]。

| パターン | 概要（原文） |
|----------|----------------|
| **Single** | 1 モデルが処理。**大半のリクエスト**はこちら [S5] |
| **Cascade** | 効率のよいモデルが下書きし、判定が承認するか強いモデルへエスカレート [S5] |
| **Critique** | 1 モデルが下書き、他モデルが並列レビューし、下書き側が修正（レビュアーは下書きを編集しない） [S5] |

選べるモデルは **プランと組織ポリシーで許可されたモデル** に限定 [S5]。

**編集部の整理（一般的な技術メモ・GitHub の性能保証ではない）**

| 方式 | 期待しうる利点 | 注意点 |
|------|----------------|--------|
| Single | シンプルでオーバーヘッドが小さい | 1 モデル能力に依存 |
| Cascade | 必要時だけ強いモデルへ | 判定ステップのコスト・遅延 |
| Critique | 複数視点のチェック | 複数モデル呼び出しのコスト |

エージェント競争は「単一の最強モデル」だけでなく、**品質・速度・コストのトレードオフをルーティングで調整する**方向へ広がっている、という読み方もできる（**編集部の推論**）。

**仕事への一言（編集部の推論）**  
社内ツールなら、まず **Single** で足りるリクエストを洗い出し、失敗が多い種類だけ **Cascade／Critique** 候補にする、と切り分けると設計議論がしやすい（GitHub の性能保証ではない）。

[S5] https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/

---

## ⑤ ベンチの数字は「推定」と「スナップショット日」を忘れない

※本節: 原文確認済み [S7] ／ 補助: 外部公開ベンチマークデータとの照合  
**一次記事:** [GitHub公式 — Fusion エネルギー推定分析（S7）](https://blog.github.com/ai-and-ml/github-copilot/how-github-copilot-fusion-can-save-energy-on-coding-agent-tasks/)

**この節の要点（先に）:** **成功数・成功率**はベンチマーク上の **試行結果**。**Wh** はトークン使用量などに基づく **モデル推定値**であり、データセンターの実測テレメトリではない。**コスト**は **成功・失敗を含む各試行**について **[S7] で報告された試行あたりの平均**。**66 タスク × 5 回＝330 試行**の結果を、**2026-11-19** 時点のスナップショットの次点と比較している。エネルギー削減率は **点推定と Monte Carlo レンジ**を分けて読む。

**公式の数値・条件（本文）**

| 項目 | 内容 [S7] |
|------|-----------|
| ベンチマーク | **Terminal-Bench 4.1**（タスク成功は自動テストで判定） |
| 試行設計 | **66 タスク × 各構成 5 回 = 330 試行** |
| リーダーボード | **2026-11-19** 時点のスナップショットを参照 |
| 集計 | 成功・失敗を含む試行について、**コストは試行あたり平均**、**Wh は推定エネルギー**を [S7] が報告 |
| Wh の性質 | トークン使用量からの **モデル推定**＋施設 **PUE**（電力使用効率の係数）。**データセンター実測テレメトリではない** |
| コストの性質 | ベンチ各試行の **平均コストとして表に記載**（Wh 推定と同じ「電力モデル推定」ではない）[S7] |
| 閉源モデル | 性能が近い **オープンウェイトモデルへの対応づけ**（モデリング仮定を含む） |
| ログの差 | **要約呼び出し（summary）** の集計範囲は、ログによって異なりうる |
| 適用範囲 | ベンチマーク上のコーディングエージェントタスク。**個人の日常利用の電力ではない** |

**主要結果（成功率＝試行結果、Wh＝モデル推定、コスト＝試行あたり平均として報告）**

| 構成 | 成功数/330 | 成功率 | 試行あたり推定 Wh | 試行あたり平均コスト |
|------|------------|--------|-------------------|----------------------|
| Copilot Fusion Max | 235 | 71.2% | **471** | $6.02 |
| 分析時点（2026-11-19）の次点: Claude Code with Opus 5.5 Max | 217 | 65.8% | **800** | $14.30 |
| 最高スコアのオープンウェイト: Claude Code with Kimi K3.1 Pro | 197 | 59.7% | **258** | $3.29 |

- **471 Wh / 800 Wh** は上記 **Wh 推定手法**による値（Fusion 側も閉源モデルの対応づけを含む）[S7]。**$6.02 / $14.30 等**は表どおり **試行あたり平均コスト** [S7]。
- **分析時点の次点**と比べ、Fusion の試行あたり推定エネルギーは **約 41% 少ない**（点推定）[S7]。次点を **800 Wh に固定**したうえでの Monte Carlo では **36%〜46%** のレンジ（トークン種別エネルギーと PUE の不確実性を反映）[S7]。

**外部公開ベンチマークデータとの補助照合（独立再現ではない）**

[S7] は **2026-11-19** 時点の Terminal-Bench 4.1 リーダーボード・スナップショットを参照している [S7]。本稿では **2026-12-27** に Harbor Hub の公開ページ（表示上 **Terminal-Bench 4.1.1** 等、更新日・版が異なる可能性あり）を閲覧し、**成功率の整合性のみ**を補助確認した。**11月19日参照分と12月27日閲覧分を同一条件の比較としては扱わない。**

| 照合項目 | 本稿での扱い |
|----------|----------------|
| 成功率（例: Fusion 系 **71.2%**） | 公開リーダーボードと **[S7] 記述の整合**を確認（補助照合） |
| 66 タスク規模・ベンチ名 | 公開メタデータと [S7] の記述を照合 |
| エネルギー **471 Wh / 800 Wh** 等 | **[S7] 原文の推定手法**を要約（再計算・再現は **未実施**） |
| 約 41%（点推定）・36%〜46% レンジ | **[S7] 原文どおり**（独立検証 **未実施**） |
| 実測電力・データセンター計測 | **未確認**（[S7] も推定であると明記） |

- 公開リーダーボード: https://hub.harborframework.com/orgs/terminal-bench/datasets/terminal-bench/6/leaderboard  
- ベンチリポジトリ: https://github.com/harbor-framework/terminal-bench  

**編集部の整理:** 成功数差はベンチ上の差。厳密な統計検定は本稿では行わない。「常に優位」とは読まない。

[S7] https://blog.github.com/ai-and-ml/github-copilot/how-github-copilot-fusion-can-save-energy-on-coding-agent-tasks/

**→ シリーズ第4回:** ベンチマーク・コスト・エネルギー推定の読み方

---

## 従来の運用と今回の技術から見える変化（編集部の整理）

※**公式が「従来 vs 新方式」を一式で検証した表ではない** — 編集部が、業界でよくある運用と [S1][S3][S5][S6] の記述を **対比イメージ**として並べたもの。優位の実証ではない。

| テーマ | 従来によくあるアプローチ | 今回の記事が示す注目点（出典範囲内） |
|--------|--------------------------|--------------------------------------|
| Qubot [S1] | 人がナレッジや手順を手動整備 | 実行履歴・クエリから **再利用知識**と **PR 可能な改善**を自動抽出 |
| Skills [S3] | 都度プロンプトを書く | **`SKILL.md` として手順をファイル化**し共有 |
| Evals [S6] | 出力を都度目視確認 | **入力例（stimuli）／採点ルール（graders）** で期待を定義し **繰り返し検証** |
| Fusion [S5] | モデルを手動で固定選択 | タスクに応じ **ルーティング**（Single／Cascade／Critique） |

---

## AIエージェント運用の4要素（編集部の独自整理）

4本の公式記事（Qubot・Skills・Evals・Fusion ルーティング／分析）を、**読者が運用イメージを持てるよう**編集部が並べ替えた枠組みです。**GitHub が公式に発表した統合アーキテクチャではありません**（**編集部の推論**）。

1. **知識を蓄積する — Qubot [S1]**  
   過去の実行履歴やクエリから、再利用できる情報を整える（社内事例としての読み方）。
2. **手順を標準化する — Skills [S3]**  
   作業の進め方を `SKILL.md` として記録・共有する。
3. **品質を検証する — Evals [S6]**  
   期待する結果を定義し、繰り返しテストする。
4. **処理を最適化する — Fusion [S5][S7]**  
   タスクに応じてモデルや処理方式（Single／Cascade／Critique 等）を使い分ける。**[S7]** はベンチ上のエネルギー・コスト推定の分析で、**[S5]** はルーティングの FAQ — 同じ「Fusion」名でも **記事の役割は異なります**。

---

## 3軸メモ（考察・事実ではない）

| 軸 | 本稿での位置づけ |
|----|------------------|
| **信頼性** | 5 本の公式記載＋S7 の **外部公開ベンチ**との成功率補助照合。エネルギー推定の独立再現は **未実施** |
| **先進性** | Fusion の **マルチモデル・ルーティング**（Single/Cascade/Critique）は、固定単一モデルより運用自由度が高い方向の一例 [S5] |
| **実用性** | Skills／Evals は **手順の資産化と回帰チェック** [S3][S6]。Qubot は **社内データ分析の継続改善**の参考 [S1]。読者環境へそのまま転用する保証はない |

---

## 読者向け：明日から試せる3ステップ（編集部の提案）

GitHub 公式機能の再現手順ではなく、本稿の考え方を **一般の業務改善**に当てはめた提案です（読者環境での動作は保証しません）。

1. **繰り返し作業を1つ選ぶ** — 週次報告、データ集計、定型メールなど。
2. **`SKILL.md` に手順を記録する** — 入力例・期待する出力・例外時の扱いを書く（Skills [S3] の発想）。
3. **3つのテストで確認する** — 正常系・境界条件・誤入力の stimuli を用意し、期待どおりか確認する（Evals [S6] の発想）。

**Copilot でそのまま試す手順・サンプル・プロンプト全文**は、下記 **有料第5回** にまとめています（本節は発想の入口です）。

---

## シリーズ・フォロー

| 回 | タイトル | 種別 |
|----|----------|------|
| **1（本回）** | GitHub Copilot のいま：Skills・Evals・Fusion の全体像 | 無料 |
| 2 | エージェントに「学習ループ」を組み込む — Qubot から学ぶ | 無料 |
| 3 | AIエージェントの品質をどう評価するか — Evals の考え方 | 無料〜有料導線 |
| 4 | ベンチマーク・コスト・エネルギー推定の読み方 | 無料 |
| 5 | **個人開発者のための Copilot Skills 実践ガイド｜SKILL.md・Evals・改善プロンプト付き** | **有料** |

**フォロー**していただくと、第2回以降の公開時にフィードで届きます。

### 有料第5回への導線（本稿との役割分担）

| | 無料第1回（本稿） | 有料第5回 |
|--|-------------------|-----------|
| 役割 | 公式5本の整理・誤解防止・**考え方** | **Copilot 上で** Skill／Eval を回す実践キット [S3][S6] |
| 範囲 | [S1][S3][S5][S6][S7] | [S3][S6] のみ（数値・他テーマの再掲なし） |

**有料記事タイトル（note 掲載時）**  
【有料・第5回】個人開発者のための Copilot Skills 実践ガイド｜SKILL.md・Evals・改善プロンプト付き

**有料稿に同梱しているもの**（有料記事本文と同一構成）:

1. **Skill 選定シート**
2. **配置パス正本**（`~/.copilot/skills/` 等）＋ **完成版 SKILL.md サンプル**（リリースノート題材・編集部例）
3. **Eval 10 ステップ手順表** ＋ **stimuli／graders の具体例**（通常・情報不足・境界）
4. **Copilot 向けコピペプロンプト 4 本**（定義・Eval 作成・失敗分析・1 点改善）
5. **改善記録シート** ＋ **公開前の実践チェック**

価格・note 上の販売設定は公開時に確定してください。目次の詳細は `note-paid-outline.md` を参照。

---

## ソース一覧（URL）

| id | 採用理由（短） | 公開日 | URL |
|----|----------------|--------|-----|
| S1 | Qubot／社内分析・学習ループ | 2026-12-22 | https://blog.github.com/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/ |
| S3 | Copilot Skills | 2026-12-21 | https://blog.github.com/ai-and-ml/github-copilot/these-are-the-copilot-skills-github-employees-use-every-day/ |
| S5 | Copilot Day FAQ／Fusion ルーティング | 2026-12-17 | https://blog.github.com/ai-and-ml/how-github-copilot-fusion-picks-a-model-and-other-questions-from-github-copilot-day/ |
| S6 | Evals ガイド | 2026-12-16 | https://blog.github.com/ai-and-ml/github-copilot/how-to-use-evals-to-make-github-copilot-more-effective/ |
| S7 | エネルギー推定分析 | 2026-12-15 | https://blog.github.com/ai-and-ml/github-copilot/how-github-copilot-fusion-can-save-energy-on-coding-agent-tasks/ |