#!/usr/bin/env bash
# Build the submission zip (CLAUDE.md, Submission). Usage: scripts/package_submission.sh NAME CHECKPOINT_DIR
set -euo pipefail

name="$1"
checkpoint="$2"
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="$repo/dist/$name"

rm -rf "$out" "$repo/dist/$name.zip"
mkdir -p "$out/code" "$out/checkpoint"

cp "$repo/docs/report/main.pdf" "$out/report.pdf"
cp "$repo/README.md" "$out/"
cp -r "$repo/src" "$repo/configs" "$repo/scripts" "$repo/tests" "$out/code/"
cp "$repo/evaluate_checkpoint.py" "$repo/requirements.txt" "$repo/pyproject.toml" "$repo/uv.lock" "$out/code/"
mkdir -p "$out/code/data"
cp "$checkpoint"/{adapter_config.json,adapter_model.safetensors,tokenizer.json,tokenizer_config.json,chat_template.jinja} \
    "$out/checkpoint/"

find "$out" \( -name "__pycache__" -o -name ".pytest_cache" -o -name ".ruff_cache" -o -name "*.pyc" \) -prune -exec rm -rf {} +
cmp "$repo/evaluate_checkpoint.py" "$out/code/evaluate_checkpoint.py"

(cd "$repo/dist" && zip -qr "$name.zip" "$name")
unzip -l "$repo/dist/$name.zip"
