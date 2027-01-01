# Applied fact gate — 2027-01-01

**Reviewer:** applied-fact-gate (S4)  
**Audited:** 2027-01-01 22:57 JST（班長 S3 実稿化後・初回ゲート）  
**Inputs:** `data/raw/2027-01-01/sources-trusted.json`, `drafts/2027-01-01-readable.md`, `drafts/2027-01-01/applied/` 実稿 **5** 本

## Scope

| # | File | Primary source |
|---|------|----------------|
| 1 | `applied-01-access-sql-uat-vba.md` | C140 (+ S21 in [AP] / Sources) |
| 2 | `applied-02-onprem-llm-practice.md` | C124 |
| 3 | `applied-03-agent-swarm-message-board.md` | C127 (+ S14, S23 in [AP] / Sources) |
| 4 | `applied-04-ai-delegate-three-steps.md` | C113 (+ S14 in [AP] / Sources) |
| 5 | `applied-05-engineer-survival-2027.md` | C119 (+ S12, S14 in [AP] / Sources) |

## Checks

| Check | Result | Notes |
|-------|--------|-------|
| Stub / placeholder なし | OK | `applied-*-topic.md` 削除済み；`writer が執筆` なし；5 ファイル各 400 文字超 |
| 引用 id が trusted に存在 | OK | C113,C119,C124,C127,C140,S12,S14,S21,S23 — JSON 照合済み |
| Sources 表 URL と JSON 一致 | OK | 表掲載 URL を機械照合（exit 0） |
| Facts の主張は収集抜粋の [Cx] のみ | OK | 新規ファクト・新 URL なし |
| [AP] 分離 | OK | Application / Try it は `## Application [AP]` および行頭 `[AP]` |
| readable との数値矛盾 | OK | 例：applied-03 の掲示板 **約 1 万**は readable [S14] の約 1 万と一致；C119 の 1/2・1/3 は [C119] 抜粋のみ |
| Zenn/note 単独の業界断定 | OK | 断定は [Cx] 著者記録または [AP] に限定 |

## Verdict: PASS

応用稿 5 本は実稿化済み。note 化（S5）は未実施。