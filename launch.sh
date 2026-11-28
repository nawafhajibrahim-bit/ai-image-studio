#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
URL="http://127.0.0.1:7860"
LOG_FILE="$DIR/webui.log"

if ! curl -sf "$URL/api/models" >/dev/null 2>&1; then
    nohup "$DIR/.venv/bin/uvicorn" app:app --app-dir "$DIR" --host 127.0.0.1 --port 7860 >"$LOG_FILE" 2>&1 &
    for _ in $(seq 1 30); do
        if curl -sf "$URL/api/models" >/dev/null 2>&1; then
            break
        fi
        sleep 0.3
    done
fi

if command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$URL" >/dev/null 2>&1 &
fi
echo "RX 580 Image Generator is running at $URL"
