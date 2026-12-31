#!/bin/bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RUNTIME="$REPO_ROOT/.prototype/runtime.json"

if [[ ! -f "$RUNTIME" ]]; then
  echo "プロトタイプは起動していません。"
  exit 0
fi

pid="$(python3 -c "import json, pathlib; print(json.loads(pathlib.Path('$RUNTIME').read_text()).get('pid',''))")"
if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
  kill "$pid"
  echo "停止しました (pid $pid)"
else
  echo "プロセスは既に終了しています。"
fi
rm -f "$RUNTIME"