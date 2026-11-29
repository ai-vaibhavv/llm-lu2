# GRPO fine-tuning of Qwen2.5-0.5B-Instruct on arithmetic

Group Relative Policy Optimization (DeepSeekMath, arXiv 2402.03300) with TRL's `GRPOTrainer` and a LoRA
adapter, trained on the provided arithmetic question-answer pairs. The model is scored with the provided
`evaluate_checkpoint.py`, which is unmodified.

| | Test accuracy (100 questions) |
|---|---|
| Base model `Qwen/Qwen2.5-0.5B-Instruct` | 30.00 % (30/100) |
| GRPO + LoRA, `checkpoint/` | FINAL_ACCURACY |
| Change | CHANGE |

## Layout

```
report.pdf        one-page report
checkpoint/       LoRA adapter (adapter_config.json names Qwen/Qwen2.5-0.5B-Instruct) + tokenizer files
code/
  evaluate_checkpoint.py   provided evaluator, unchanged
  src/                     data.py, rewards.py, train.py, validate.py, evaluate.py, failures.py, config.py
  configs/grpo_lora.yaml   every hyperparameter of the submitted run
  tests/                   pytest suite
  scripts/                 molab helpers and the packaging script
  requirements.txt         dependency versions (Python 3.13)
  pyproject.toml, uv.lock  the same versions for uv
```

## Setup

Python 3.13 and a CUDA GPU. From `code/`, with [uv](https://docs.astral.sh/uv/):

```bash
uv sync --locked
```

or with pip: `python3.13 -m venv .venv && .venv/bin/pip install -r requirements.txt`.
The commands below use `uv run`; with pip, replace `uv run python` with `.venv/bin/python`.

## Dataset preparation

Copy the provided files into `code/data/` (they are not included):

```
code/data/train.txt   666,566 question/answer pairs
code/data/test.txt    100 question/answer pairs (the benchmark)
```

There is no other preparation. `src/train.py` does the following itself, with seed 42:

1. Shuffles `train.txt` and holds out 200 pairs as a validation set, written to `runs/<name>/validation.txt`.
2. Samples 1,600 training prompts from the remaining 666,366 pairs.

`test.txt` is used only for the baseline and the final evaluation. No test question appears in `train.txt`.

## Commands

All commands run from `code/`.

**Baseline** (the base model, the provided `evaluate()` at its defaults):

```bash
uv run python -m src.evaluate --name baseline
```

**Training** (200 GRPO steps, about 37 min on one RTX PRO 6000):

```bash
uv run python -m src.train --config configs/grpo_lora.yaml --name grpo-lora
```

This saves a checkpoint every 25 steps and scores each one on the 200 validation pairs with the provided
`evaluate()`. It writes `runs/grpo-lora/validation.jsonl` and copies the step with the best validation
accuracy to `runs/grpo-lora/best/`. The test set plays no part in the choice.

**Evaluation of the trained checkpoint** (the provided `evaluate_checkpoint()` at its defaults):

```bash
uv run python -m src.evaluate --name final --checkpoint runs/grpo-lora/best
```

or for the submitted adapter: `uv run python -m src.evaluate --name final --checkpoint ../checkpoint`.
The same as calling `evaluate_checkpoint("../checkpoint")` from `evaluate_checkpoint.py`.

**Failure analysis** (failure kinds, accuracy by question type, and fixed/broken questions against the baseline):

```bash
uv run python -m src.failures results/final/<file>.json --baseline results/baseline/<file>.json --output failures.md
```

**Tests:** `uv run pytest -q`

## Reproducibility

- **Seed 42** for the validation split, the prompt sample and TRL (`grpo.seed`).
- **Hyperparameters:** all of them are in `configs/grpo_lora.yaml`. A run writes its commit, config and
  overrides to `runs/<name>/meta.json`.
- **Prompt:** training uses the evaluator's prompt exactly (question + `ANSWER_INSTRUCTION`, chat template).
- **Evaluation settings:** identical for the baseline and the trained model (greedy, `max_new_tokens=512`,
  `batch_size=1`, `seed=42`).
- **Sampling:** GRPO sampling is stochastic, so a re-run gives a very similar but not bit-identical adapter.
- **Hardware:** NVIDIA RTX PRO 6000 Blackwell (96 GB), torch 2.15.0+cu132, bf16.
