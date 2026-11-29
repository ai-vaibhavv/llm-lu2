#!/usr/bin/env bash
# Build the molab environment from scratch (MOLAB.md step 5). Usage: bash scripts/molab_setup.sh [WORK_DIR]
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="${1:-/marimo/work}"
VENV="$WORK/venv"
PYTHON_VERSION="3.13"
MODEL_ID="Qwen/Qwen2.5-0.5B-Instruct"

step() { echo; echo "=== $* ==="; }

step "uv"
command -v uv >/dev/null || pip install -q uv

step "venv: Python $PYTHON_VERSION + requirements.txt"
[ -x "$VENV/bin/python" ] || uv venv -q --python "$PYTHON_VERSION" "$VENV"
uv pip install -q --python "$VENV/bin/python" -r "$REPO/requirements.txt" pyyaml ruff pytest
"$VENV/bin/python" --version

step "base model download: $MODEL_ID"
"$VENV/bin/python" -c "from huggingface_hub import snapshot_download; print(snapshot_download('$MODEL_ID'))"

step "GPU check"
"$VENV/bin/python" -c "import torch; assert torch.cuda.is_available(), 'no CUDA'; print(torch.__version__, torch.cuda.get_device_name(0))"

echo MOLAB_SETUP_DONE
