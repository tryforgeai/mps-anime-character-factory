#!/bin/bash
# Generate one image with mflux — EDIT THE CONFIG BLOCK, then run.
# ── CONFIG ─────────────────────────────────────────────────────────
BASE_MODEL="anima-base"                       # your base model tag inside ./models
MODELS_DIR="models"                           # ./models/split_files/{diffusion_models,text_encoders,vae}
LORA="runs/YOUR_LORA.safetensors"             # your trained adapter
PROMPT_FILE="prompts/my_scene.txt"
SEED=600; STEPS=30; GUIDANCE=4.5; W=832; H=1216
OUT="out.png"
# ───────────────────────────────────────────────────────────────────
set -e
cd "$(dirname "$0")/.."
.venv/bin/mflux-generate-anima \
  --model "$MODELS_DIR" --base-model "$BASE_MODEL" \
  --lora "$LORA" 1.0 \
  --prompt-file "$PROMPT_FILE" \
  --seed "$SEED" --steps "$STEPS" --guidance "$GUIDANCE" \
  --height "$H" --width "$W" \
  --output "$OUT"
