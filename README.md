# tech-trend-digest-agent

ソースニュースの日次収集 → 信頼ソース照合 → 引用付き記事 → 平易化 → **監査役 PASS** までを、**1サブ＝1役** で回すための Cursor 構成です。

## ドキュメント

- [プロレビュー（可能か・モデル）](docs/00-プロレビュー.md)
- [エージェント構成案](docs/01-エージェント構成案.md)

## サブエージェント（7体）

| name | 役 |
|------|-----|
| `news-collector` | 収集 |
| `source-trust-rater` | 信頼判定 |
| `trend-article-writer` | 初稿 |
| `plain-language-editor` | 平易化 |
| `auditor` | 監査 |
| `rules-author` | Rules 起草（メタ） |
| `skills-curator` | Skill 厳選（メタ） |

班長 = メイン Agent（オーケストレーション）。

## クイックスタート

```bash
cd /Users/apple/Projects/tech-trend-digest-agent
```

Agent チャットに `docs/01-エージェント構成案.md` の「班長へのコピペ」を貼る。

## 定刻自動化

Cursor のサブだけでは cron 不可。**GitHub Actions** や **Cloud Agent** で日次起動し、リポジトリのバッチ依頼を投げる想定（今後 `scripts/` と `.github/workflows/` を追加）。

## 関連

教材リポジトリ（文化祭たとえ）: [cursor-subagents-note-course](https://github.com/koukipapa/cursor-subagents-note-course)