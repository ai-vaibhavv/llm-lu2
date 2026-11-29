# Progress

Checkpoints in order. Tick a box only when its evidence (commit, results file, number) is written next to
it. Numbers come only from pulled-back evaluator JSON in `results/`.

## 0. Setup

- [x] 0.1 Repo `github.com/ai-vaibhavv/llm-lu2`, `evaluate_checkpoint.py` committed as given
      (sha256 `25ba1d57…accd`, `3a4cd67`)
- [x] 0.2 `CLAUDE.md` (rules, assignment brief), `MOLAB.md` (session checklist)
- [x] 0.3 uv: `pyproject.toml` pinned to `requirements.txt`, `uv.lock` (`9ba5492`)
- [x] 0.4 `src/data.py`, `src/rewards.py`, `src/config.py`, `src/evaluate.py`, `src/failures.py` + tests
- [x] 0.5 molab session up (sb-d4299690a2eb63fa, started 2026-11-29 ~15:20 CET, RTX PRO 6000 96 GB):
      repo cloned, `scripts/molab_setup.sh` ended `MOLAB_SETUP_DONE`, torch 2.15.0+cu132 sees the GPU
- [x] 0.6 `uv run pytest -q` green on molab: 9 passed (`f9a1cab`). The first run caught YAML reading
      `2e-5` as a string in config overrides, fixed there

## 1. Baseline (assignment §2)

Base model `Qwen/Qwen2.5-0.5B-Instruct`, no fine-tuning, provided `evaluate()` at its defaults
(`batch_size=1`, `seed=42`, `max_new_tokens=512`, greedy, boxed answer instruction).

- [ ] 1.1 Run `uv run python -m src.evaluate --name baseline` on molab (commit: …, GPU: …)
- [ ] 1.2 Pull back `results/baseline/<timestamp>.json`; sha256 checked
- [ ] 1.3 Baseline accuracy: **…% (…/100)**, total tokens …, seconds …
- [ ] 1.4 Re-run once to confirm greedy decoding repeats the same accuracy (…/100)

## 2. Baseline failure analysis (assignment §5, Brief analysis)

- [ ] 2.1 `uv run python -m src.failures results/baseline/<file>.json --output results/baseline/failures.md`
- [ ] 2.2 Failure kinds counted: truncated …, no_box …, unreadable_box …, sign_error …, wrong_value …
- [ ] 2.3 Accuracy split by decimal / negative / large (7+ digit) operands and by question phrasing
- [ ] 2.4 Read every wrong response by hand. Observations written below (digit dropping, carry/borrow
      errors, sign flips on "less than" / "distance", decimal alignment, rambling, box format…)
- [ ] 2.5 Same analysis on a fixed 200-pair validation subset of `train.txt` (seed 42), so later changes
      are judged off the test set

Observations (baseline):

- …

## 3. GRPO implementation (assignment §3)

- [ ] 3.1 Read the DeepSeekMath GRPO section and the TRL `GRPOTrainer` docs for trl 1.17.1: loss, KL
      (`beta`), group size, advantage normalization, `max_completion_length`
- [ ] 3.2 Reward design fixed and written down: correctness (evaluator's `numeric_answer`) + format
- [ ] 3.3 Fine-tuning approach chosen: LoRA (rank, alpha, target modules) or full
- [ ] 3.4 `src/model.py`, `src/train.py`, `configs/grpo_lora.yaml`; seed recorded
- [ ] 3.5 Validation split from `train.txt` only (size …, seed …); test answers never touched
- [ ] 3.6 `src/validate.py`: greedy validation accuracy per saved checkpoint
- [ ] 3.7 Smoke run (~20 steps) on molab: rewards logged, checkpoint saves and loads with the evaluator

## 4. Training

- [ ] 4.1 Throughput measured (steps/h); full run sized to fit the 12 h session with pull-back margin
- [ ] 4.2 Full run launched (commit …, config …, started …)
- [ ] 4.3 Reward and validation curves pulled back
- [ ] 4.4 Checkpoint selected by **validation accuracy** only: `checkpoint-…` (val …%)

## 5. Post-training evaluation (assignment §3)

- [ ] 5.1 `uv run python -m src.evaluate --name final --checkpoint runs/<run>/checkpoint-…`, defaults
- [ ] 5.2 Final accuracy: **…% (…/100)**
- [ ] 5.3 Change: … → … = **… percentage points** (relative …%), reported whatever the sign
- [ ] 5.4 `src.failures results/final/<file>.json --baseline results/baseline/<file>.json`: fixed …,
      broken …, still wrong …
- [ ] 5.5 Manual read of fixed / broken / still-wrong cases; observations below

Observations (after training):

- …

## 6. Submission (assignment §4)

- [ ] 6.1 `checkpoint/`: `adapter_config.json` (base = `Qwen/Qwen2.5-0.5B-Instruct`),
      `adapter_model.safetensors`, tokenizer files from `tokenizer.save_pretrained`
- [ ] 6.2 Packaged checkpoint loads and scores with the unmodified `evaluate_checkpoint()` (same accuracy as 5.2)
- [ ] 6.3 `README.md`: dataset preparation, exact training and evaluation commands, seed, uv setup
- [ ] 6.4 `requirements.txt` matches `pyproject.toml`
- [ ] 6.5 `scripts/package_submission.sh` builds `student_id_or_name/` zip: report.pdf, README.md, code/,
      checkpoint/
- [ ] 6.6 Zip contains no dataset, venv, intermediate results, other checkpoints, `__pycache__`, temp files
- [ ] 6.7 Fresh clone + README commands reproduce training start and evaluation

## 7. Report (assignment §5)

- [ ] 7.1 `docs/report.tex`, one page, short bullets
- [ ] 7.2 How GRPO works
- [ ] 7.3 Experimental setup
- [ ] 7.4 Hyperparameters
- [ ] 7.5 Results (baseline, final, change in percentage points)
- [ ] 7.6 Brief analysis with the manual failure analysis (optional second page: failure cases only)
- [ ] 7.7 Every number checked against `results/`
