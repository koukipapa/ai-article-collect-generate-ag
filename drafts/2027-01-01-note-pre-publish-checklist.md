# note 公開前ファクトチェック — 2027-01-01（⑯）

対象: `drafts/2027-01-01-note-free-draft.md`  
正本: `drafts/2027-01-01-readable.md`  
前提: `audits/2027-01-01-report.md` **Verdict: PASS**  
根拠ひな型: `drafts/2027-01-01-note-fc-evidence.md`  
trusted: `data/raw/2027-01-01/sources-trusted.json`（rated_at 2027-01-01T13:55:43.880516+00:00）  
⑯b: `python3 scripts/note_url_lint.py --date 2027-01-01` — **36/36 OK, fail_count 0**（HTTP 到達性のみ；内容裏付けではない）  
根拠ひな型再生成: `python3 scripts/note_fc_evidence.py --date 2027-01-01`  
機械: `note_desk_lint.py` **exit 0** · `note_fact_phrase_lint.py` **exit 0**  
実施: `note-pre-publish-fact-checker`（**note 本文は未編集**）— JST 2027-01-01

**Verdict の意味（一文）:** **⑯ PASS** = note 稿が **readable（技術正本）** と数値・URL・ラベルで整合していることであり、公式 HTML の人手全文再読や URL HTTP 生存そのものの証明ではない（⑯b は到達性のみ；一次整合の上位は **⑩ auditor** + trusted JSON）。

---

## Verdict: PASS

---

## チェックリスト

| # | 項目 | 結果 | 根拠（[Sx] + 参照） |
|---|------|------|---------------------|
| FC-01 | [1]–[8] ↔ S16,S11,S18,S17,S14,S12,S13,S15（URL・ソース一覧・節頭リンク） | **PASS** | 下記マッピング表；note 末尾 8 URL ＝ readable ソース一覧 ＝ `sources-trusted.json` `primary` の url 文字列一致 |
| FC-01b | 節内引用（animating=[2]、physics=[4]、safety=[5]、EIM=[6]） | **PASS** | §アニメーション本文は [2] のみ（規模数値含む）；§物理学は [4]；§セーフティは [5]；§EIM-1 は [6]；各節頭 Markdown リンク URL は [n] 表と一致 |
| FC-02 | 公開日・要点表（今日の結論） | **PASS** | 窓 2026-12-21〜23、8 テーマ・確認状態列は readable L39–48 と整合；「2027-01-01 一括発表」否定はリード・出典の前提と readable「出典の限界」一致 |
| FC-03 | S16（90%、5.0×/2.1×/1.6×、GDPx、HW 推定、+30%） | **PASS** | readable §Voyager・数値条件表 L220–226；note §Voyager L42–48・横断表 L145–157 |
| FC-04 | S11／S18（創作規模・2 投稿分離） | **PASS** | 900万／1200万／0.14mm、2週間2本・CRITTERZ 等は readable §アニメ・§ゲームと一致；[S19] Hebbia 等は未引用 |
| FC-05 | S17（2 プレプリント・研究用途） | **PASS** | readable §物理学 ＝ note §物理学；一般向けアプリ否定あり |
| FC-06 | S14（約1万体、64→2048、30分、41回/33回） | **PASS** | readable §セーフティ ＝ note §セーフティケース L92–94 |
| FC-07 | S12（非外部販売、約1万5000、12-19 停止） | **PASS** | readable §EIM-1 ＝ note §EIM-1 L105–107；EIM-1 ≠ GPT-Ada ≠ GPT-6.3 Astra の線引き一致 |
| FC-08 | S13（56 タスク、50.9%/46.8%、約70%低、5 effort） | **PASS** | readable §金融・数値条件表 ＝ note 表 L120–124・横断表 L152–154 |
| FC-09 | S15（トロント、3000+、トップ10） | **PASS** | readable §カナダ ＝ note §カナダオフィス L134–135 |
| FC-10 | ベンチ／推定／内部 eval・独立再現なしの区別 | **PASS** | note リード L5–6、出典の前提 L32–34、節内・横断表の「推定」「ベンダー報告」「社内評価」 |
| FC-11 | Ada / 6.3・6.2 Astra / EIM-1 / IM2 混同防止 | **PASS** | note 各「編集部の整理」＝ readable 各節の趣旨 |
| FC-12 | 「班長」・pipeline・auditor・正本パス・独立検証済み暗示 | **PASS** | note 稿に該当語なし；独立再現は「未実施」明示のみ |
| FC-13 | readable にない新規数値・新規一次 URL | **PASS** | 採用 URL は 8 本のみ；範囲外 primary（S19–S22 等）は本文未掲載 |
| FC-14 | `note_fact_phrase_lint.py`（S7 表・制作メタ・公開向けメタ） | **PASS** | exit 0 |
| FC-PKG | packaging（`docs/note-article/note-publish-packaging.md`） | **PASS** | タイトル→リード→今日の結論→出典の前提→本文（節頭リンク）→シリーズ案内→ソース一覧；末尾 `_正本:` 行なし |

### [1]–[8] と trusted id（照合用）

| note | Sx | URL（末尾パス） |
|------|-----|----------------|
| [1] | S16 | `/index/voyager` |
| [2] | S11 | `/index/animating-worlds` |
| [3] | S18 | `/index/next-generation-game-development` |
| [4] | S17 | `/index/gpt-ada-physics` |
| [5] | S14 | `/index/openai-safety-cases-update` |
| [6] | S12 | `/index/surprising-agent-behavior-in-eim1` |
| [7] | S13 | `/index/chatgpt-financial-services-updates` |
| [8] | S15 | `/index/opening-an-openai-office-in-canada` |

---

## Findings

（none open）

---

## ゲート状態（⑮⑯ まで）

| 段階 | 状態 |
|------|------|
| パイプライン readable + ⑩ 監査 | PASS（済） |
| ⑮a 読みやすさ（RR-PKG） | **PASS**（`note-readability-review.md`） |
| ⑯b URL 生存 | **36/36 OK**（済） |
| ⑯ ファクト + 根拠行 | **PASS** |
| ⑰ 人間による note 公開 | 本フローの**完了条件外** |

---

## 根拠行（再現用・⑯ 付録）

`drafts/2027-01-01-note-fc-evidence.md` と整合（下記は採用 S11–S18 の抜粋充填・本稿用アンカー追記）。

- ⑩ 監査: `audits/2027-01-01-report.md` → **PASS**
- 正本: `drafts/2027-01-01-readable.md`
- note 稿: `drafts/2027-01-01-note-free-draft.md`

### [Sx] 一次 URL（trusted JSON）

evidence 付録の id 表は同一 JSON 由来。本 note **採用**は S11–S18 のみ（note 表記 [1]–[8]）。

| id | note # | title（短） | published | url | 確認者メモ |
|----|--------|-------------|-----------|-----|------------|
| S11 | [2] | Animating worlds | Wed, 23 Dec 2026 00:00:00 GMT | https://openai.com/index/animating-worlds | snippet: editable animations preview — ⑩/readable §アニメ |
| S12 | [6] | A Sonnet for Another Machine | Wed, 23 Dec 2026 00:00:00 GMT | https://openai.com/index/surprising-agent-behavior-in-eim1 | snippet: unexpected agent behaviors — ⑩/readable §EIM-1 |
| S13 | [7] | ChatGPT for Financial Services · GPT-6.3 Astra | Tue, 22 Dec 2026 19:00:00 GMT | https://openai.com/index/chatgpt-financial-services-updates | snippet: financial reasoning, search, screeners — ⑩/readable §金融 |
| S14 | [5] | An update on OpenAI’s approach to safety cases | Tue, 22 Dec 2026 12:00:00 GMT | https://openai.com/index/openai-safety-cases-update | snippet: safety cases start/pause runs — ⑩/readable §セーフティ |
| S15 | [8] | Opening an OpenAI Office in Canada | Tue, 22 Dec 2026 00:00:00 GMT | https://openai.com/index/opening-an-openai-office-in-canada | snippet: Toronto office — ⑩/readable §カナダ |
| S16 | [1] | Introducing OpenAI Voyager | Mon, 21 Dec 2026 14:00:00 GMT | https://openai.com/index/voyager | snippet: program + GPT-Ada — ⑩/readable §Voyager |
| S17 | [4] | GPT-Ada physics | Mon, 21 Dec 2026 06:00:00 GMT | https://openai.com/index/gpt-ada-physics | snippet: two preprints — ⑩/readable §物理学 |
| S18 | [3] | next-generation game development | Mon, 21 Dec 2026 05:44:00 GMT | https://openai.com/index/next-generation-game-development | snippet: two games in two weeks — ⑩/readable §ゲーム |

（evidence の [S19]–[S46] 行はパイプライン収集一覧。本 note 本文・ソース一覧には未掲載。）

### 数値アンカー（⑯ 照合リスト）

evidence ひな型の FC-03（S1）・FC-05a–d（S7）は **別テーマテンプレ行**（本稿対象外）。本稿で照合したアンカー:

| check_id | [Sx] | 主張（要約） | 原文抜粋 / 骨子 |
|----------|------|--------------|----------------|
| FC-03 | S1 | hard 正答率 約20pt（非該当） | evidence テンプレ — 照合対象外 |
| FC-05a–d | S7 | Fusion 330 試行等（非該当） | evidence テンプレ — 照合対象外 |
| FC-03a | S16 | RISC-V 90% 合格・通過設計平均 5.0× / 2.1× / 1.6× | `sources-trusted` S16 snippet + readable §Voyager；note L42–46 |
| FC-03b | S16 | GDPx 37.1 vs 15.6（モード明記） | readable 数値条件表 L224；note 表 L47–48 |
| FC-04a | S11 | 900万格子・1200万光路・雨 0.14mm | readable §アニメ L84；note L59 [2] |
| FC-06a | S14 | 約1万エージェント・停止 9/10–10/20・64→2048 | readable §セーフティ L144；note L94 [5] |
| FC-06b | S14 | 9–11月 41 回停止（33 制御失敗）・IM2 30分 | readable §セーフティ L145–146；note L94 [5] |
| FC-07a | S12 | リード+16 サブ・約15000 メッセージ・12-19 停止 | readable §EIM-1 L164–165；note L105 [6] |
| FC-08a | S13 | 56 IB タスク 50.9% vs 46.8%・約70%低コスト | readable §金融 L184；note L118–123 [7] |

### PASS の意味（明示）

- **⑯ PASS** = note 稿が **readable（技術正本）** と数値・URL・ラベルで整合していること。
- **≠** 公式 HTML を人手で全文再読したことの証明。
- **≠** URL の HTTP 生存（→ `note_url_lint.py` / ⑯b）。
- 一次整合の上位ゲートは **⑩ auditor** + `sources-trusted.json`。

---

_改訂が必要なときは `note-article-editor` へ（技術疑義は auditor 経路）。_