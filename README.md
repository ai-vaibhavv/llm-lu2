# GRPO fine-tuning of Qwen2.5-0.5B-Instruct for arithmetic

This submission fine-tunes `Qwen/Qwen2.5-0.5B-Instruct` with Group Relative Policy Optimization (GRPO,
DeepSeekMath, arXiv 2402.03300), using TRL's `GRPOTrainer` and a LoRA adapter, on the provided arithmetic
question-answer pairs. Both the base model and the fine-tuned model are scored with the provided, unmodified
`evaluate_checkpoint.py`.

## Results

| Model | Test accuracy (100 questions) |
|---|---|
| `Qwen/Qwen2.5-0.5B-Instruct` (baseline) | 30.00 % (30/100) |
| GRPO + LoRA (`checkpoint/`) | **80.00 % (80/100)** |
| **Change** | **+50.00 percentage points** (+166.7 % relative) |

Both rows come from the provided evaluator at its default settings: greedy decoding, `max_new_tokens=512`,
`batch_size=1`, `seed=42`, and the boxed-answer prompt.

## Contents

```
report.pdf                     one-page report (page 2: references and failure-case appendix)
README.md                      this file
checkpoint/                    the submitted LoRA adapter, loadable with evaluate_checkpoint()
  adapter_config.json          names the base model Qwen/Qwen2.5-0.5B-Instruct
  adapter_model.safetensors    LoRA weights (r=16, 8.8M parameters)
  tokenizer.json, tokenizer_config.json, chat_template.jinja
code/
  evaluate_checkpoint.py       provided evaluator, unchanged
  configs/grpo_lora.yaml       every hyperparameter of the submitted run
  src/data.py                  reads the question/answer files, builds the evaluator's prompt, splits off validation
  src/rewards.py               GRPO rewards: exact-match correctness (the evaluator's parser) and boxed format
  src/train.py                 training entry point: GRPO + LoRA, validation every 25 steps, best checkpoint kept
  src/validate.py              runs the provided evaluate() on the validation split during training
  src/evaluate.py              baseline and checkpoint evaluation through the provided evaluator
  src/failures.py              failure analysis: error kinds and questions fixed/broken by training
  src/plots.py                 the report's training/outcome figure
  src/config.py                YAML config loading with command-line overrides
  requirements.txt             pinned dependency versions (Python 3.13)
  pyproject.toml, uv.lock      the same versions for uv
```

## Requirements

- Python 3.13
- One NVIDIA GPU with CUDA. The run used an RTX PRO 6000 (96 GB); training uses about 60 GB with these settings.
- About 2 GB of disk space for the base model, which is downloaded from the Hugging Face Hub on first use.

## Installation

From `code/`, with pip:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

or with [uv](https://docs.astral.sh/uv/): `uv sync --locked`, then prefix every command below with `uv run`.

## Dataset preparation

The dataset is not included. Copy the provided files into `code/data/`:

```
code/data/train.txt   666,566 question/answer pairs (alternating lines)
code/data/test.txt    100 question/answer pairs, the benchmark
```

Nothing else needs preparing. `src/train.py` makes the split itself, with seed 42:

1. It shuffles `train.txt` and holds out 200 pairs as a validation set, saved to `runs/<name>/validation.txt`.
2. It samples 1,600 training prompts from the remaining pairs.

`test.txt` is used only for the baseline and final evaluations, never for training, rewards, tuning or checkpoint
selection. No test question appears in `train.txt`.

## Usage

Run all commands from `code/`.

### 1. Baseline

Scores the untrained base model with the provided `evaluate()` (about 4 min):

```bash
python -m src.evaluate --name baseline
```

### 2. Training

200 GRPO steps, about 36 min on one RTX PRO 6000:

```bash
python -m src.train --config configs/grpo_lora.yaml --name grpo-lora
```

The run saves a checkpoint every 25 steps (`runs/grpo-lora/checkpoint-<step>/`) and scores each one on the 200
validation pairs with the provided `evaluate()`; the scores go to `runs/grpo-lora/validation.jsonl`. At the end it
copies the checkpoint with the best validation accuracy to `runs/grpo-lora/best/`. The submitted checkpoint is
step 200, at 80.0 % validation accuracy.

### 3. Evaluation of a trained checkpoint

The submitted adapter:

```bash
python -m src.evaluate --name final --checkpoint ../checkpoint
```

or a checkpoint you trained yourself: `python -m src.evaluate --name final --checkpoint runs/grpo-lora/best`.
This calls the provided `evaluate_checkpoint()` with its default settings. The results JSON is written to
`results/<name>/`.

The provided script works directly too: set `checkpoint_path = ROOT / "../checkpoint"` in
`evaluate_checkpoint.py` and run `python evaluate_checkpoint.py`. Its `__main__` block uses `batch_size=4`; the
reported numbers use the default `batch_size=1`.

### 4. Failure analysis (optional)

```bash
python -m src.failures results/final/<file>.json --baseline results/baseline/<file>.json --output failures.md
python -m src.plots --run runs/grpo-lora --baseline results/baseline/<file>.json \
    --final results/final/<file>.json --output figure
```

The first command counts error kinds and lists the questions fixed, broken or still wrong after training. The
second draws the report's Fig. 2.

## Method summary

| | |
|---|---|
| Base model | `Qwen/Qwen2.5-0.5B-Instruct`, bf16, frozen |
| Adapter | LoRA r=16, alpha=32, dropout 0.05, on q/k/v/o/gate/up/down projections (8.8M trainable, 1.75 %) |
| GRPO | G=8 completions per prompt, 8 prompts per update, 200 steps (1,600 prompts, one pass) |
| Objective | DeepSeekMath GRPO loss (`loss_type: grpo`), group mean/std advantages, KL beta=0.04, clip epsilon=0.2, one update per batch |
| Optimizer | learning rate 3e-4, cosine schedule, 10 warmup steps |
| Sampling | temperature 1.0, up to 512 completion tokens |
| Reward | 1.0 if the last `\boxed{}` equals the answer (the evaluator's `numeric_answer`), plus 0.2 for exactly one boxed number |
| Prompt | the evaluator's prompt exactly: question + boxed-answer instruction, chat template |
| Checkpoint selection | best validation accuracy (200 held-out training pairs, greedy) over steps 0, 25, ..., 200 |

## Reproducibility

- **Seed:** 42 for the validation split, the prompt sample and TRL (`data.seed`, `grpo.seed`).
- **Configuration:** every hyperparameter is in `configs/grpo_lora.yaml`. A run writes its resolved config,
  git commit and command-line overrides to `runs/<name>/meta.json`. Any field can be overridden, e.g.
  `--set grpo.max_steps=100`.
- **Determinism:** evaluation is greedy and repeatable. GRPO samples completions at temperature 1.0 on the GPU, so
  a new training run gives a very similar but not bit-identical adapter.
- **Software:** Python 3.13, torch 2.15.0 (CUDA 13.2 build), transformers 5.22.2, trl 1.17.1, peft 0.21.2,
  accelerate 1.15.0, datasets 5.2.0.
- **Hardware and time:** one NVIDIA RTX PRO 6000 Blackwell (96 GB). Training took 36 min; each test evaluation
  took about 4 min.

## References

- Z. Shao et al., *DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models*,
  arXiv:2402.03300, 2024.
- TRL `GRPOTrainer`: https://huggingface.co/docs/trl/grpo_trainer
- E. J. Hu et al., *LoRA: Low-Rank Adaptation of Large Language Models*, ICLR 2022.
