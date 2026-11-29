# GRPO fine-tuning of Qwen2.5-0.5B-Instruct for arithmetic

This project trains `Qwen/Qwen2.5-0.5B-Instruct` on the given arithmetic questions with GRPO, the
reinforcement learning method from the DeepSeekMath paper. It uses TRL's `GRPOTrainer` and trains a small LoRA
adapter. The base model and the trained model are both scored with the given `evaluate_checkpoint.py`, which is
unchanged.

## Results

| Model | Test accuracy on 100 questions |
|---|---|
| `Qwen/Qwen2.5-0.5B-Instruct`, no training | 30.00% (30/100) |
| GRPO with LoRA, the adapter in `checkpoint/` | 68.00% (68/100) |
| Change | +38.00 percentage points, or +126.7% relative |

Both numbers come from the given evaluator with its default settings. It uses greedy decoding, at most 512 new
tokens, batch size 1, seed 42 and the boxed-answer prompt.

## What is in the submission

```
report.pdf                     the report, one page plus references and failure examples
README.md                      this file
checkpoint/                    the trained LoRA adapter, it loads with evaluate_checkpoint()
  adapter_config.json          names the base model Qwen/Qwen2.5-0.5B-Instruct
  adapter_model.safetensors    LoRA weights, rank 16, 8.8M parameters
  tokenizer.json, tokenizer_config.json, chat_template.jinja
code/
  evaluate_checkpoint.py       the given evaluator, unchanged
  configs/grpo_lora.yaml       all hyperparameters of the submitted run
  src/data.py                  reads the data files, builds the evaluator's prompt, makes the validation split
  src/rewards.py               the two rewards: correct answer and boxed format
  src/train.py                 training script with GRPO and LoRA
  src/validate.py              scores the validation set during training with the given evaluate()
  src/evaluate.py              scores the base model or a checkpoint on the test set
  src/config.py                reads the YAML config and command-line overrides
  requirements.txt             exact package versions for Python 3.13
  pyproject.toml, uv.lock      the same versions for uv
```

## Requirements

You need Python 3.13 and one NVIDIA GPU with CUDA. The run used an RTX PRO 6000 with 96 GB, and training used
about 60 GB. The base model is about 1 GB and is downloaded from the Hugging Face Hub the first time it is needed.

## Installation

Run these commands inside `code/`:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

If you use [uv](https://docs.astral.sh/uv/), run `uv sync --locked` and put `uv run` in front of every command
below.

## Data

The dataset is not part of the submission. Copy the two given files into `code/data/`:

```
code/data/train.txt   666,566 question and answer pairs, one line each
code/data/test.txt    100 question and answer pairs, the benchmark
```

You do not need to prepare anything else. The training script makes the split itself with seed 42. It shuffles
`train.txt`, keeps 200 pairs as a validation set and samples 1,600 training questions from the rest. The
validation pairs are saved to `runs/<name>/validation.txt`.

The test file is only used for the two test evaluations. It is never used for training, rewards, tuning or choosing
the checkpoint. None of its questions appear in `train.txt`.

## How to run

All commands run from `code/`.

### 1. Baseline

This scores the base model with the given `evaluate()`. It takes about 4 minutes.

```bash
python -m src.evaluate --name baseline
```

### 2. Training

This runs 200 GRPO steps. It took 63 minutes on one RTX PRO 6000 while a second run shared the GPU.

```bash
python -m src.train --config configs/grpo_lora.yaml --name grpo-lora
```

The script saves a checkpoint every 25 steps in `runs/grpo-lora/checkpoint-<step>/`. After each save it scores
the 200 validation questions with the given `evaluate()` and writes the score to `runs/grpo-lora/validation.jsonl`.
At the end it copies the checkpoint with the best validation score to `runs/grpo-lora/best/`. In the submitted run
the best step was 175, with 79.0% on validation.

### 3. Test evaluation

To score the submitted adapter:

```bash
python -m src.evaluate --name final --checkpoint ../checkpoint
```

To score a checkpoint you trained yourself, use `--checkpoint runs/grpo-lora/best` instead. Both commands call
the given `evaluate_checkpoint()` with its default settings and write a JSON file to `results/<name>/`.

You can also run the given script directly. Set `checkpoint_path = ROOT / "../checkpoint"` in
`evaluate_checkpoint.py` and run `python evaluate_checkpoint.py`. Note that its `__main__` block uses batch size
4, while the reported numbers use the default batch size of 1.

## Method

| Setting | Value |
|---|---|
| Base model | `Qwen/Qwen2.5-0.5B-Instruct` in bf16, kept frozen |
| Adapter | LoRA with rank 16, alpha 32 and dropout 0.05 on the q, k, v, o, gate, up and down projections. This is 8.8M trainable parameters, 1.75% of the model |
| GRPO | 8 answers per question, 8 questions per update, 200 steps, 1,600 questions seen once |
| Loss | the DeepSeekMath GRPO loss with group-normalized advantages, KL weight 0.04, clip 0.2 and one update per batch |
| Optimizer | learning rate 1e-5 with cosine decay and 10 warmup steps |
| Sampling | temperature 1.0 and at most 512 new tokens |
| Reward | 1 if the last `\boxed{}` holds the right number, checked with the evaluator's own parser, plus 0.2 if the answer has exactly one boxed number |
| Prompt | the same prompt the evaluator uses |
| Checkpoint choice | the best validation score over steps 0, 25, 50 and so on up to 200 |

## Reproducibility

- The seed is 42 for the validation split, the training sample and TRL.
- Every hyperparameter is in `configs/grpo_lora.yaml`. Each run saves its full config, its git commit and any
  command-line overrides in `runs/<name>/meta.json`. You can change a setting from the command line, for example
  `--set grpo.max_steps=100`.
- Evaluation is greedy, so it gives the same result every time. Scoring the same checkpoint again gives the same
  accuracy.
- The submitted run was trained by following this README from a fresh install.
- Training is not exactly repeatable. The model samples answers at temperature 1.0, and GPU sums in bf16 are not
  always added in the same order. A tiny difference changes one sampled answer, and GRPO then learns from a
  different batch. Two runs with the same code, config and seed split after about 5 steps.
- Two such runs were made, and the submitted one was picked by validation before either test score was seen:

  | Run | Best validation | Test accuracy |
  |---|---|---|
  | submitted | 79.0% at step 175 | 68.00% |
  | second run | 76.5% at step 125 | 64.00% |

  Their validation scores stayed within 3 points of each other at every check. A new training run should land
  close to these numbers, but not exactly on them.
- Software: Python 3.13, torch 2.15.0 with CUDA 13.2, transformers 5.22.2, trl 1.17.1, peft 0.21.2, accelerate
  1.15.0 and datasets 5.2.0.
- Hardware: one NVIDIA RTX PRO 6000 Blackwell with 96 GB on molab [4]. Training took 63 minutes and each test
  evaluation took about 4 minutes.

## References

1. Z. Shao et al. DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models. Technical
   report, DeepSeek-AI, 2024.
2. L. von Werra et al. TRL: Transformer Reinforcement Learning. https://github.com/huggingface/trl
3. E. J. Hu et al. LoRA: Low-Rank Adaptation of Large Language Models. ICLR 2022.
   https://iclr.cc/virtual/2022/poster/6319
4. marimo team. molab: hosted marimo notebooks with GPUs. https://molab.marimo.io
