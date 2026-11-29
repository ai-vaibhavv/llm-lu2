#!/usr/bin/env bash
# Build the molab environment from scratch with uv (MOLAB.md step 5). Usage: bash scripts/molab_setup.sh
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODEL_ID="Qwen/Qwen2.5-0.5B-Instruct"
export UV_PROJECT_ENVIRONMENT="${UV_PROJECT_ENVIRONMENT:-/marimo/work/venv}"

step() { echo; echo "=== $* ==="; }
cd "$REPO"

step "uv"
command -v uv >/dev/null || pip install -q uv
uv --version

step "uv sync --locked into $UV_PROJECT_ENVIRONMENT"
uv sync --locked
uv run python --version

step "base model download: $MODEL_ID"
uv run python -c "from huggingface_hub import snapshot_download; print(snapshot_download('$MODEL_ID'))"

step "GPU check"
uv run python -c "import torch; assert torch.cuda.is_available(), 'no CUDA'; print(torch.__version__, torch.cuda.get_device_name(0))"

echo MOLAB_SETUP_DONE
