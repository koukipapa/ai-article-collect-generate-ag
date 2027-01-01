#!/bin/bash
# Start dashboard server and open browser (same logic as the Desktop .app).
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec "$REPO_ROOT/desktop-app/Contents/MacOS/launch"