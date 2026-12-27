---
name: run-daily-batch
description: 技術動向の日次バッチを班長経由で順番実行するときの手順。日次パイプライン・今日の記事・収集から記事まで、と言われたら使う。
---

# 日次バッチ

1. JST で今日の `YYYY-MM-DD` を決める
2. 班長が `.cursor/rules/daily-pipeline-order.mdc` の順でサブを起動
3. 依頼文の正本: `docs/01-エージェント構成案.md` の「班長へのコピペ」
4. PASS 後のみユーザーへ投稿判断を相談（自動公開しない）