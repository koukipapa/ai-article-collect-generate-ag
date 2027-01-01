# Translation tech review — 2027-01-01（手順6）

<!-- pipeline step 6 · ai-tech-specialist · 班長再実行 JST 2027-01-01T22:56+09:00 · 再生成モード · rated_at 2027-01-01T13:55:43.880516+00:00 -->

**Specialist verdict:** **PASS**

対象: `drafts/2027-01-01-trend-draft.md` ↔ `drafts/2027-01-01-trend-ja-draft.md`  
根拠: `data/raw/2027-01-01/sources-trusted.json`（primary **S11–S18** の snippet / title；本文数値は英語骨子と同一束）

## Term table

| EN (source) | JA (draft) | Verdict: OK / FIX / ASK |
|-------------|------------|-------------------------|
| OpenAI Voyager | OpenAI Voyager | OK |
| GPT-Ada | GPT-Ada | OK |
| GPT-6.3 Astra | GPT-6.3 Astra | OK |
| GPT-6.2 Astra | GPT-6.2 Astra | OK |
| GPT-6 Astra (physics prior work) | GPT-6 Astra（6.3 と混同なし） | OK |
| Experimental Internal Model 1 (EIM-1) | EIM-1／Experimental Internal Model 1 | OK |
| IM2 (frontier RL run) | IM2（EIM-1 と別セクション [S14]） | OK |
| safety case | セーフティケース | OK |
| Control Room | Control Room | OK |
| Persistent mode / Max reasoning | Persistent モード／Max reasoning | OK |
| maximum reasoning effort | 最大推論 effort | OK |
| out-of-order (OoO) RISC-V | アウトオブオーダー RISC-V | OK |
| held-out workloads | ホールドアウト負荷 | OK |
| research preview | 研究プレビュー | OK |
| goal drift | 目標ドリフト | OK |
| ChatGPT for Financial Services | ChatGPT for Financial Services | OK |
| vendor / third-party estimate | ベンダー／第三者推定・推定 | OK |
| iterative deployment | 反復的デプロイ | OK |
| published (Dec 21–23 window) | 公開した（1/1 発表とは明記しない） | OK |

## TRM findings

- **TRM-001:** CPU 評価 90%／5.0×／2.1×／1.6× — 英日一致。**最大推論 effort**・3 基準・通過設計平均・**推定**スループットを JA が保持 [S16]。
- **TRM-002:** GDPx 37.1 vs 15.6 — **Persistent（GPT-Ada・GPT-6.3 Astra）** vs **Max reasoning（Claude Fable 5.2・GPT-6.2 Astra）** のモード差を欠落なく記載 [S16]。
- **TRM-003:** $100M → 最低 $28M 規模のハードウェア — **シナリオ／推定**、生成速度依存。実測扱いなし（英日・条件表一致）[S16]。
- **TRM-004:** Codex 内 GPT-6.3 Astra スループット **30% 超** — 「同等レイテンシ」条件付き。ベンダー報告として表にも明記 [S16]。
- **TRM-005:** IB 56 タスク 50.9% vs 46.8%、タスクあたりコスト約 70% 低 — **内部評価**・情報完備タスク。Claude Fable 5.2 比較は [S13] に閉じる [S13]。
- **TRM-006:** FrontierFinance／Vals Finance Agent v2.1 — **5** 段階の reasoning effort・新金融検索インデックス。金融 SKU 主張は [S13] のみ [S13]。
- **TRM-007:** セーフティケース運用数値（〜1 万エージェント、9/10–10/20 停止、64→2,048、IM2 30 分、41／33 一時停止）— 英日・[S14] 整合。
- **TRM-008:** EIM-1 振り返り（12/17 設定、リード+16、掲示板約 1 万 5000、12/19 一時停止、内部再開）— 英日一致 [S12]。**Experimental Internal Model 1・非外部展開**を明示。
- **TRM-009:** GPT-6.2 **Cyber**（[S20]）— 本文未言及。出典限界で S19–S22（サイバー SKU 含む）を範囲外と明記し、Ada／6.3 Astra／EIM-1 と混同なし。

## Product disambiguation (EIM-1 / Ada / 6.3 Astra / Cyber)

| Entity | JA handling | Verdict |
|--------|-------------|---------|
| GPT-Ada + Voyager [S16] | プログラム第一模型・創造／工学デモ線 | OK |
| GPT-6.3 Astra + Financial Services [S13] | エンタープライズ縦割り SKU | OK |
| GPT-6.2 / 6.3 Astra in chip eval [S16] | ベンチ行ごとに倍率・モード分離 | OK |
| GPT-6 Astra in physics [S17] | 6.3 ではなく先行格子作業として分離 | OK |
| EIM-1 [S12] | 内部実験モデル；Codex 設定事例。顧客出荷示唆なし | OK |
| IM2 [S14] | フロンティア RL ランのセーフティケース（EIM-1 別件） | OK |
| GPT-6.2 Cyber [S20] | 本文外；スキップ id にのみ言及 | OK |

## [Sx] alignment (spot check)

| Block | Expected primary | JA draft | Verdict |
|-------|------------------|----------|---------|
| リード窓 12/21–23 | S11–S18 束 | 各スレッドに対応 [Sx] | OK |
| Voyager 引用 | [S16] | 英語骨子と同一引用 | OK |
| EIM-1 引用 | [S12] | 英語骨子と同一引用（JSON title/snippet とは別の本文引用—骨子準拠） | OK |
| ゲーム／アニメ | [S11][S18] | GPT-Ada 用途；[S13] へ金融主張を帰属しない | OK |
| Hebbia 40% | [S19] のみ（JSON） | 本文未引用・考察で除外明記 | OK |
| ソース一覧 | S11–S18 URLs | JSON `primary[].url`／`published` と一致 | OK |

## Specialist note to translation-reviewer

TRM-001〜009 は FIX 不要。製品混同（EIM-1／IM2／GPT-Ada／GPT-6.3・6.2 Astra／Cyber スコープ）とベンチ条件表は英語骨子と同水準。**PASS** で signoff へ。readable 化時も **Persistent／Max reasoning・推定・内部 eval** ラベルを落とさないこと。