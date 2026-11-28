#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "Starting RX 580 Local Image Generator Web UI on http://127.0.0.1:7860 ..."
exec "$DIR/.venv/bin/uvicorn" app:app --app-dir "$DIR" --host 127.0.0.1 --port 7860
