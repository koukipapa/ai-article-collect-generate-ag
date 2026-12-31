# 独自価値パック（⑬b）

パイプライン⑬の **補助** — 競合 URL の自動収集は行わない（Agent + 人手）。

| 成果物 | 生成 |
|--------|------|
| `note-differentiation-report.md` | 本稿シグナル・差分たたき台 |
| `note-reader-templates.md` | SKILL / eval / 改善ループひな型 |
| `note-free-paid-matrix.md` | 無料 vs 有料の切り分け |
| `data/raw/{date}/note-value-pack.json` | メタ |

```bash
python scripts/note_value_pack.py --date YYYY-MM-DD
```

UI: **⑬b 独自価値パック** / **競合差分 Agent 依頼文**

`note-sales-quality` の SQ-05 は `differentiation-report` 生成で一部充足（URL 記入は Agent 後）。