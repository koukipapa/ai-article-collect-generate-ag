# note 公開向けパッケージング（⑭・外部レビュー反映）

`readable.md` は技術正本。**note-free-draft.md** は読者向け商品。ファクトは維持し、**制作・パイプラインのメタ**は載せない。

## 構成（ファーストビュー）

1. **タイトル**
2. **リード**（1段落目はキャッチコピー寄り。長い除外・検証凡例は **出典の前提** に集約。**制作ラベル「フック:」は出さない**）
3. **今日の結論**（要点表）
4. **出典の前提**（1ブロックに統合：限界・選定理由・確認状態の凡例）
5. 本文各節 → シリーズ案内 → **ソース一覧（URL）のみ**

**禁止:** リードの前に引用ブロック3連続。結論表より下に回す。

## 読者向けに言い換える（内部語禁止）

| 載せない（例） | 言い換え |
|----------------|----------|
| `_正本: drafts/…-readable.md` 末尾行 | 削除 |
| `trusted JSON` / `context-only` / `S23–S46` の採否表 | 「本稿では触れない別軸の記事」等、読者向け1〜2文 |
| `⑮⑯ PASS` / `pipeline` / `auditor` | 削除（ゲートは画面・別ファイル） |
| 「売れる保証はせず、公開後メトリクスで検証」 | 削除（有料は **読者の作業短縮** を1行で） |

## 出典表記（note）

- 各節の見出し直後に **一次記事への Markdown リンク**（サイト名）
- 本文の `[S16]` は **節内2〜3回まで**。詳細は節末 URL または末尾表
- 末尾 **ソース一覧（URL）** は必須（readable と一致）。`note_desk_polish.py` が **# 列を [1]〜に統一**し、公開日を `YYYY-MM-DD`、言語列は削除

## 有料第5回 CTA（無料回末尾）

- 守る: 新規数値・新URL なし（readable / paid-outline の範囲）
- 足す: **1行の便益** ＋ **チェック項目名2〜3個のチラ見せ**（データ保持・監視失敗時停止・ベンチ検証など。`config/note-reader-ux.yaml` / `note_reader_ux.py`）
- 避ける: 防御だけの「新規数値なし」連打

## プロ10名デスク基準（自動仕上げ）

記事生成後、**必ず**次を実行する（一気通貫に組み込み済み）:

1. `note_desk_polish.py` — `[S11]`→`[1]`〜、ソース表同期、語尾整形、**読者UX**（リード軽量化・ひとことでフック・有料CTA抜粋・用語マイクロ補足。`--no-reader-ux` 可）
2. `note_desk_lint.py` — 残存 `[Sx]`・「とは書きません」・内部語を **FAIL**
3. `note_fact_phrase_lint.py` — 制作メタ・正本行など  
4. `note_x_post.py` — X 投稿文 `drafts/{date}-x-post.txt`（誘導: `config/note-promo.yaml` のプロフィール URL）。UI の **X用コピー → 投稿** でクリップボード＋ `x.com/intent/tweet`

| 指摘（評価） | 対策 |
|--------------|------|
| 内部 ID が残る | polish で [Sx]→[n] |
| 「〜とは書きません」露出 | polish + DESK-02 |
| 「〜とも。」メモ調 | polish + DESK-03 |
| 冒頭が硬い | `note_reader_ux` + リード1行ナビ |
| 「ひとことで」とリード段落が同趣旨で二重 | `trim_duplicate_agent_lead` + `trim_duplicate_scope_line` |
| 推敲で節・表行が消える | `note_content_guard.py`（スナップショット警告＋必須フレーズ復元） |
| 復元文がリンク行直後に誤挿入・誤 [n] | `note_content_guard`: **編集部の整理** 直前へ挿入 + `force_reader_cite` |
| 用語括弧二重・[9] 孤立・引用並び | `note_post_finish.py`（polish 末尾で自動実行 + lint） |
| 横断ベンチ表の転記漏れ | `note_bench_sync.py`（readable 正本から行追記） |
| 用語補足の重複・抜け | `config/note-reader-ux.yaml` 初出1回ルール + `note_desk_lint` LEAD/BENCH |
| 有料CTAが弱い | チェック例チラ見せ（`note-reader-ux.yaml`） |
| 専門用語 | 初出マイクロ補足（SKU・OoO 等） |

## 機械チェック

`python3 scripts/note_desk_lint.py` → `note_fact_phrase_lint.py` — いずれか FAIL なら ⑭ へ差し戻し。