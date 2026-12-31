#!/usr/bin/env python3
"""⑬b: 独自価値・読者テンプレ・無料/有料切り分け（競合差分のたたき台。URL収集は Agent）。"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def _title_from_draft_or_readable(date: str) -> str:
    for rel in (f"drafts/{date}-note-free-draft.md", f"drafts/{date}-readable.md"):
        t = _read(ROOT / rel)
        m = re.search(r"^#\s+(.+)$", t, re.M)
        if m:
            return m.group(1).strip()
    return date


def extract_draft_signals(text: str) -> dict:
    return {
        "editorial_blocks": len(re.findall(r"編集部の整理", text)),
        "work_tips": len(re.findall(r"仕事への一言", text)),
        "verified_sections": len(re.findall(r"原文確認済み", text)),
        "source_tags": sorted(set(re.findall(r"\[S\d+\]", text))),
        "has_series_table": "シリーズ" in text and "| 回 |" in text,
        "has_reader_steps": "明日から試せる" in text or "3ステップ" in text,
        "has_limitations": "出典の限界" in text or "独立" in text and "再現" in text,
        "chars": len(text),
    }


def competitor_urls_filled(brief: str) -> int:
    n = 0
    for line in brief.splitlines():
        if line.startswith("|") and "http" in line.lower():
            if "プラットフォーム" in line or "---" in line:
                continue
            n += 1
    return n


def build_differentiation_report(date: str) -> str:
    draft = _read(ROOT / "drafts" / f"{date}-note-free-draft.md")
    brief = _read(ROOT / "drafts" / f"{date}-note-competitor-brief.md")
    title = _title_from_draft_or_readable(date)
    sig = extract_draft_signals(draft)
    urls = competitor_urls_filled(brief)

    lines = [
        f"# 独自価値・競合差分レポート — {date}",
        "",
        f"対象: {title}",
        f"生成: `{datetime.now(timezone.utc).isoformat()}` — `note_value_pack.py`（事実の自動追加なし）",
        "",
        "## 本稿から抽出したシグナル（機械）",
        "",
        "| 項目 | 値 |",
        "|------|-----|",
    ]
    for k, v in sig.items():
        if k == "source_tags":
            v = ", ".join(v[:12]) + ("…" if len(v) > 12 else "")
        lines.append(f"| {k} | {v} |")

    lines.extend(
        [
            "",
            "## 競合調査の状態",
            "",
            f"- `note-competitor-brief.md` に **URL 記載行:** {urls} 件",
            "- **0件** のとき → 下の Agent 依頼文で note / Zenn / Qiita を調査し、記録表を埋める",
            "",
            "## 差別化のたたき台（本稿に既にある要素 — 競合文と照合せよ）",
            "",
            "1. **出典分離** — 5本を統合ロードマップと言わない [S1][S3][S5][S6][S7]",
            "2. **数値の性質** — 試行結果 / Wh 推定 / コスト報告を分離（§5）",
            "3. **補助照合の限界** — Harbor は成功率のみ・日付違いを同一比較にしない",
            "4. **実務ブロック** — 仕事への一言・3ステップ（編集部提案）",
            "5. **シリーズ・有料の切り分け** — 無料=解説、有料=テンプレ同梱（`note-free-paid-matrix.md`）",
            "",
            "## 不足しがちな論点（競合と比較して埋める）",
            "",
            "| 論点 | 本稿 | 競合で多い欠落 |",
            "|------|------|----------------|",
            "| Qubot≠再学習 | あり | 混同しがち |",
            "| Evals の stimuli/graders | あり | 触れない記事多い |",
            "| Fusion ルーティング3方式 | あり | 単一モデル論のみ |",
            "| ベンチ日付・エネルギー推定 | あり | 41%切り取りのみ |",
            "| 読者が明日やること | 3ステップ | 要約止まり |",
            "",
            "## 次アクション",
            "",
            "1. UI「競合差分 Agent 依頼文をコピー」→ `note-differentiation-analyst`",
            "2. 記録表に URL を最低 **2件**（プラットフォーム混在可）",
            "3. 差分が取れたら note 稿 **本文は変えず**、リード1文だけ追記候補を `note-differentiation-report` にメモ",
            "",
        ]
    )
    return "\n".join(lines)


def build_reader_templates(date: str) -> str:
    return f"""# 読者向けテンプレート集 — {date}

> **編集部の成果物** — GitHub 公式の機能保証ではない。`readable` / note 稿の事実を増やさない。

## 1. SKILL.md ひな型（[S3] 発想）

```markdown
# skill-name
## いつ使う
- （週次報告など、繰り返しタスクを1行で）

## 入力
- ユーザーが渡すデータの例

## 手順
1.
2.

## 期待する出力
- フォーマット例

## 例外
- 空入力時 / 形式不正時
```

## 2. 評価チェックリスト（[S6] 発想）

| # | 種別 | 入力（stimulus） | 合格条件（grader） |
|---|------|------------------|-------------------|
| 1 | 正常系 | | |
| 2 | 境界 | | |
| 3 | 誤入力 | | |

## 3. 改善ループメモ（[S1] 発想・一般化）

1. ログまたは履歴から失敗例を3件ピックアップ
2. 分類（入力不足 / 手順曖昧 / ツール制限）
3. SKILL または手順の PR 案を1つ書く
4. 上記チェックリストで再実行

## 4. 無料記事 vs 有料回（参照）

`drafts/{date}-note-free-paid-matrix.md` を正とする。
"""


def build_free_paid_matrix(date: str) -> str:
    paid = _read(ROOT / "drafts" / f"{date}-note-paid-outline.md")
    has_paid = bool(paid.strip())
    return f"""# 無料 vs 有料 — 価値の切り分け — {date}

|  | 無料 note 稿 | 有料第5回（Skills 実践ガイド） |
|--|--------------|-------------------|
| **目的** | 公式5本の整理・誤解防止 | 手順・テンプレの持ち帰り |
| **事実** | [S1][S3][S5][S6][S7] の範囲のみ | 新規数値・新規一次 URL **禁止** |
| **読者の得** | 全体像・比較の仕方・3ステップ | SKILL テンプレ・eval 表・プロンプト集 |
| **再掲** | ベンチ数値の全文は無料で既出 | 深掘りは手順化のみ |

## 有料で約束しないこと

- 本稿にないベンチ再計算・Harbor の最新順位の保証
- GitHub 製品のサポート・動作保証

## 有料アウトライン

{"`drafts/{date}-note-paid-outline.md` あり" if has_paid else "（未生成 — ⑭で生成）"}
"""


def run(date: str) -> dict:
    paths = {
        "differentiation": ROOT / "drafts" / f"{date}-note-differentiation-report.md",
        "templates": ROOT / "drafts" / f"{date}-note-reader-templates.md",
        "matrix": ROOT / "drafts" / f"{date}-note-free-paid-matrix.md",
    }
    paths["differentiation"].write_text(build_differentiation_report(date), encoding="utf-8")
    paths["templates"].write_text(build_reader_templates(date), encoding="utf-8")
    paths["matrix"].write_text(build_free_paid_matrix(date), encoding="utf-8")

    # append to competitor brief if no auto section yet
    brief_p = ROOT / "drafts" / f"{date}-note-competitor-brief.md"
    if brief_p.is_file():
        b = _read(brief_p)
        marker = "## 自動抽出（⑬b）"
        if marker not in b:
            sig = extract_draft_signals(_read(ROOT / "drafts" / f"{date}-note-free-draft.md"))
            brief_p.write_text(
                b.rstrip()
                + f"\n\n{marker}\n\n"
                + f"- 編集部ブロック: {sig['editorial_blocks']} / 仕事への一言: {sig['work_tips']} / 出典タグ: {len(sig['source_tags'])} 種\n"
                + f"- 詳細: `drafts/{date}-note-differentiation-report.md`\n",
                encoding="utf-8",
            )

    meta = ROOT / "data" / "raw" / date / "note-value-pack.json"
    meta.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "date": date,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "paths": {k: str(v.relative_to(ROOT)) for k, v in paths.items()},
        "competitor_urls_filled": competitor_urls_filled(_read(brief_p)),
    }
    meta.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True)
    args = ap.parse_args()
    payload = run(args.date)
    print(json.dumps(payload, ensure_ascii=False))


if __name__ == "__main__":
    main()