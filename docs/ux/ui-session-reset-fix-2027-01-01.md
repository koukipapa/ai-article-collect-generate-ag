# UI 障害: リセット表示と緑チェックの矛盾（2027-01-01 修正）

## 症状

- 上部に「リセット済み」「査読スコアは表示しません」
- パイプラインは各ステップ **未着手 / 次はここ** なのに、ファイル行が **✓**（存在する扱い）
- 公開ゲート・信頼スコアが常に「未到達」

## 原因

1. **初回ロードで毎回セッションリセット**  
   `prototype/app.js` の起動処理が `resetUiSession({ archive: false })` を呼んでいた。  
   デスクトップアプリを開くたびに `ui-session.json` が `awaiting_run: true` になり、ディスク上の前回成果物はそのまま残る。

2. **表示ロジックの不一致**  
   サーバーは `files[].counts_now`（今回実行分のみ true）を返すが、UI は `files[].exists` だけで ✓ を描画していた。

3. **（副次）退避時に `data/raw/YYYY-MM-DD/` が残る**  
   リセット退避は `drafts/` と `audits/` のみで、収集 JSON が残りステップ①だけチェックが付きやすかった。

## 修正内容

| ファイル | 変更 |
|----------|------|
| `prototype/app.js` | 起動時の `resetUiSession({ archive: false })` を **削除**。`fileExistMark()` で ✓ / △（前回残存）/ ○ を `counts_now` に合わせて表示。 |
| `prototype/serve.py` | `UI_VERSION` 50。API に `ui_stale_artifacts` を追加。 |
| `prototype/styles.css` | 前回残存ヒント用 `.file-stale-hint` |
| `scripts/archive_run_artifacts.py` | 退避時に `data/raw/{date}/` も `_archive` へ移動。 |
| `scripts/run_daily_pipeline.py` | 一気通貫完了時、`run_started_at` が null のときフォールバック（表示が戻るように）。 |

## 利用者向け：いま矛盾表示のままのとき

1. ブラウザを **ハードリロード**（サーバー再起動で `ui_version` 50 を確認）
2. **一気通貫**を実行する、またはツールバーの **状態を更新（退避してリセット）** で前回ファイルを退避してから再実行

意図的な「未着手」表示のまま前回ファイルを残す場合は、ファイル行が **△（前回残存）** になるのが正しい挙動です。

## 検証

- 一気通貫完了 → アプリを閉じて再度開く → セッションが `awaiting_run: false` のまま、ステップに ✓ が付くこと
- 状態を更新（退避）後 → 未着手＋ファイルが無いか △ のみであること

---

## 追記: 接続拒否（ERR_CONNECTION_REFUSED）2027-01-01

### 症状

`127.0.0.1:8765` で接続拒否。`runtime.json` の pid は死んでいるのに、起動ログが `reuse server` になることがある。

### 原因

デスクトップ `launch` が **プロセス生存（kill -0）だけ** で再利用判定し、HTTP が死んでいる／`runtime.json` が古い場合にブラウザだけ開いていた。

### 修正

- `desktop-app/Contents/MacOS/launch`: `/api/meta` の **HTTP 応答必須**。失敗時は自動再起動。
- `scripts/start-prototype.sh`: ターミナルから `.app` と同じ起動。
- `scripts/stop-prototype.sh`: 古い `runtime` のあとポート占有プロセスも止める。

起動: `./scripts/start-prototype.sh` またはデスクトップ `.app` 再ダブルクリック。

### 幽霊 `running` → `interrupted`（UI 51）

- `scripts/pipeline_job.py`: `read_job()` 時に `run_daily_pipeline` プロセス不在なら `state: interrupted`
- `run_daily_pipeline.py`: ジョブに `pid` を記録
- UI: 偽「実行中」を出さず、黄バナーと実行ログで再実行を促す

### デスクトップに .app が見えない問題

インストール自体は `~/Desktop/AI記事収集生成AG.app` に出力済みのことが多い（アイコンは他ファイルに埋もれやすい）。
`install-desktop-app.sh` は **Finder で .app を選択表示** し、**`AI記事収集生成AGを開く.command`**（黒いターミナル系アイコン）も同時に置く。