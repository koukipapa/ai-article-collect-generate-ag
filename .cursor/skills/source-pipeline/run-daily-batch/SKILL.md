---
name: run-daily-batch
description: 技術動向の日次バッチを班長経由で順番実行するときの手順。日次パイプライン・今日の記事・収集から記事まで、と言われたら使う。
---

# 日次バッチ

1. JST で今日の `YYYY-MM-DD` を決める
2. （任意）`make collect` で `data/raw/YYYY-MM-DD/sources.json` を生成
3. 班長が `.cursor/rules/daily-pipeline-order.mdc` の **10段** 順でサブを起動
4. 依頼文の正本: `docs/01-エージェント構成案.md` の「班長へのコピペ」
5. translation-signoff・editorial-integrity・auditor がすべて PASS 後のみ投稿判断を相談（自動公開しない）