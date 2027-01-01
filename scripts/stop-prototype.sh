#!/bin/bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RUNTIME="$REPO_ROOT/.prototype/runtime.json"

if [[ ! -f "$RUNTIME" ]]; then
  echo "プロトタイプは起動していません。"
  exit 0
fi

pid="$(python3 -c "import json, pathlib; print(json.loads(pathlib.Path('$RUNTIME').read_text()).get('pid',''))")"
port="$(python3 -c "import json, pathlib; print(json.loads(pathlib.Path('$RUNTIME').read_text()).get('port','8765'))" 2>/dev/null || echo 8765)"
if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
  kill "$pid"
  echo "停止しました (pid $pid)"
else
  echo "プロセスは既に終了しています。"
fi
rm -f "$RUNTIME"

# Port still busy but runtime was stale (e.g. crash without cleanup)
for try_pid in $(lsof -ti ":${port}" 2>/dev/null || true); do
  if [[ -n "$try_pid" ]]; then
    kill "$try_pid" 2>/dev/null || true
    echo "ポート ${port} の残プロセスを停止しました (pid $try_pid)"
  fi
done