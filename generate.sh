#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROMPT="${1:-a cinematic photo of a futuristic desert city at sunset, highly detailed}"
OUT="${2:-$DIR/outputs/cli_output.png}"

exec "$DIR/bin/sd-cli" \
  -m "$DIR/models/DreamShaper_8_pruned.safetensors" \
  -p "$PROMPT" \
  -n "ugly, blurry, low quality, deformed, bad anatomy, watermark, text" \
  -W 512 -H 512 \
  --steps 20 \
  --cfg-scale 7.0 \
  --sampling-method euler_a \
  --scheduler karras \
  --vae-tiling \
  -s -1 \
  -o "$OUT"
