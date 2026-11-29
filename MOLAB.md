# molab session checklist

What to do at the start and end of every working session. The molab sandbox is wiped when a session
ends, so every session rebuilds from nothing, and this file is the order to do it in. The rules behind it
are in `CLAUDE.md`, under *Environment*.

**Budget:** a molab session lives **12 h**. Note the session start time. Never start a run that cannot
finish *and* be pulled back before the 12 h mark.

---

## Start of session

### 1. Local machine (before opening molab)

```bash
cd /run/media/vaibhav/Projects/LU2_programming_assignment
git status            # anything uncommitted is invisible to molab
git push origin main  # molab only runs what is on GitHub
git log --oneline -1  # the commit this session runs
```

### 2. Open molab and connect Claude

1. Start a molab notebook session with a GPU (RTX PRO 6000).
2. Save the sandbox's marimo token on one line in `.molab/<label>.token` (gitignored), for example `.molab/sb1.token`.
3. Connect Claude Code with the `marimo-pair` skill (sandbox URL plus token file). Claude sends a toast in the
   notebook once it is connected.

### 3. Notebook cells

If the notebook still has these cells, run them. If it is empty, create them:

```python
import marimo as mo
```

```python
github_token = mo.ui.text(
    kind="password",
    label="GitHub token (read-only, ai-vaibhavv/llm-lu2)",
    full_width=True,
)
github_token
```

Paste a fine-grained GitHub token into the box (Contents: read-only, this repo only), then click
outside it. **Never paste it into chat or into code.** The token lives only in kernel memory and has to be
entered again every session. Re-running the cell clears it. A 401/403 on clone means the token has
expired, so make a new one (GitHub → Settings → Developer settings → Fine-grained tokens).

### 4. Clone the repo on molab

Claude does this through the notebook connection. The token goes with each git command and is never
written to disk. The same thing as a cell, if done by hand:

```python
import base64
import subprocess

auth = base64.b64encode(f"x-access-token:{github_token.value.strip()}".encode()).decode()
header = ["-c", f"http.extraHeader=Authorization: Basic {auth}"]
subprocess.run(["git", *header, "clone", "-q",
                "https://github.com/ai-vaibhavv/llm-lu2.git", "/marimo/work/llm-lu2"])
subprocess.run(["git", "-C", "/marimo/work/llm-lu2", "log", "--oneline", "-1"])
```

Later commits are pulled the same way (`git ... -C /marimo/work/llm-lu2 pull -q`).

### 5. Build the environment (a few minutes)

```bash
bash /marimo/work/llm-lu2/scripts/molab_setup.sh
```

This runs `uv sync --locked` into `/marimo/work/venv` (Python 3.13, the versions in `uv.lock`, plus the `dev`
group: `ruff`, `pytest`). It also downloads `Qwen/Qwen2.5-0.5B-Instruct` into the Hugging Face cache and
checks that torch can see the GPU. It must end with `MOLAB_SETUP_DONE`. Every command on molab after that
runs with `UV_PROJECT_ENVIRONMENT=/marimo/work/venv uv run ...` from `/marimo/work/llm-lu2`. Below, `uvr` is
short for that.

### 5b. Start CUDA MPS (before any GPU run)

```bash
export CUDA_MPS_PIPE_DIRECTORY=/marimo/work/mps/pipe CUDA_MPS_LOG_DIRECTORY=/marimo/work/mps/log
mkdir -p $CUDA_MPS_PIPE_DIRECTORY $CUDA_MPS_LOG_DIRECTORY && nvidia-cuda-mps-control -d
```

Every GPU job exports the same `CUDA_MPS_PIPE_DIRECTORY`. Measured 2026-11-29: two GRPO runs at once took 38 s/step
each without MPS and 28.7 s/step each with it. Launch jobs with `PYTHONUNBUFFERED=1`, or their printed training
logs only reach the log file when Python's buffer flushes.

### 6. Sanity check

```bash
cd /marimo/work/llm-lu2
export UV_PROJECT_ENVIRONMENT=/marimo/work/venv
uv run pytest -q
```

Run the untrained baseline once per code change to the evaluation path, at the evaluator's defaults
(`batch_size=1`), and record it.

---

## During the session

- Code changes happen **locally**, then commit, push and pull on molab at that commit.
- Measure throughput on a short run before sizing a long one. Its expected duration plus pull-back time
  must fit in what is left of the 12 h.
- Launch long runs in the background with their log in `runs/<name>/train.log`, so a dropped notebook
  connection does not kill them:
  `cd /marimo/work/llm-lu2 && PYTHONUNBUFFERED=1 UV_PROJECT_ENVIRONMENT=/marimo/work/venv CUDA_MPS_PIPE_DIRECTORY=/marimo/work/mps/pipe nohup uv run python -m src.train --config configs/<name>.yaml > runs/<name>/train.log 2>&1 &`
- Data the code needs that exists only locally goes up with
  `uv run python scripts/upload_data.py LOCAL REMOTE URL TOKEN_FILE` (data only, never code; ~150 KB/s).

## End of session

1. **Pull back** every finished run before the sandbox dies, because anything left on molab is lost:
   `bash scripts/pull_back.sh <sandbox URL> .molab/<label>.token /marimo/work/llm-lu2/runs <run> runs/`
   It tars the run on molab, serves it with `mo.download`, fetches it with `curl`, and checks the sha256 on
   both ends (~8 MB/s). Do not send large files through `execute-code.sh` output.
2. Record the numbers (accuracy, tokens, seconds, commit) in the report notes in the same session.
3. Commit and push locally.
4. A run that cannot finish before the session dies is written down as lost, not assumed finished.
