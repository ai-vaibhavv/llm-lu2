# LLM LU2: working rules

LU2 programming assignment. Use **GRPO** (Group Relative Policy Optimization, DeepSeekMath; TRL's
`GRPOTrainer`) to fine-tune `Qwen/Qwen2.5-0.5B-Instruct` on the arithmetic problems in `data/`. Then compare
test accuracy before and after training, using the provided evaluator. The molab start-of-session and
end-of-session checklist is `MOLAB.md`.

## The assignment

- **Baseline:** the untrained base model, scored on the 100 test pairs with the provided `evaluate()`.
- **Training:** GRPO on `data/train.txt`. The reward design, hyperparameters and fine-tuning approach (LoRA
  or full fine-tuning) are our choice, and each choice is stated in the report.
- **Checkpoint selection** uses training signals or an **internal validation split cut from
  `data/train.txt`**, never the test set. The selected checkpoint is scored with the provided
  `evaluate_checkpoint()`.
- **Results** are reported as accuracy before, accuracy after and the change in percentage points, whatever
  the outcome. An unchanged or lower accuracy is reported as it is.
- **Grading** (15 pts): improvement on a *hidden* test set (2), the checkpoint loads and evaluates with
  the provided evaluator and training instructions are given (2), the percentage change is correct (2),
  reproducibility and clean packaging (1), the report (8: one page, all 5 sections, and a manual failure
  analysis). A fair comparison and careful analysis count for more than the size of the gain. The hidden
  test set rewards generalization, so we never tune against `data/test.txt`.

### Submission

One zip archive, built by a script, never by hand:

```
student_id_or_name/
  report.pdf
  README.md          exact training and evaluation commands, dataset preparation, random seed
  code/              all training code (src/, configs/, scripts/, tests/, requirements.txt,
                     evaluate_checkpoint.py as given)
  checkpoint/        LoRA: adapter_config.json (base model = Qwen/Qwen2.5-0.5B-Instruct),
                     adapter_model.safetensors, tokenizer files from tokenizer.save_pretrained(...)
                     Full fine-tuning: config, every weight shard and index, tokenizer files
```

The archive **excludes** the dataset, virtual environments, intermediate results and checkpoints other
than the selected one, `__pycache__` and temp files. Before handing in, the packaged `checkpoint/` is
loaded and scored with the unmodified `evaluate_checkpoint()`.

### Report (`report.pdf`)

**One page** of very short bullets, in exactly these sections: *How GRPO works*, *Experimental setup*,
*Hyperparameters*, *Results*, *Brief analysis*. Brief analysis includes the manual failure analysis:
which kinds of question the base model gets wrong, whether fine-tuning fixed them, and whether it broke
anything the base model got right. One optional extra page is allowed, **only** for more failure-case
detail. The report is LaTeX in `docs/report.tex`, compiled with tectonic
(`../abacus/tectonic -X compile docs/report.tex --outdir docs`). Every number in it comes from a pulled-back
evaluator JSON in `results/`.

## Given files are fixed

- `evaluate_checkpoint.py` is the assignment's evaluator. It is **never edited, not even reformatted**:
  it ships exactly as given (ruff excludes it). Our code only imports from it: `evaluate`,
  `evaluate_checkpoint`, `extract_answer`, `numeric_answer`, `ANSWER_INSTRUCTION`, `MODEL_ID`.
  The reward uses the evaluator's own `numeric_answer`, so training and evaluation score answers the same way.
- **The environment is managed with uv.** `pyproject.toml` declares the dependencies, pinned to the given
  `requirements.txt` versions (Python 3.13). `uv.lock` locks them, and `uv sync --locked` builds the
  environment. Everything runs through `uv run` (`uv run python -m src.train ...`, `uv run pytest`,
  `uv run ruff check`). Never use bare `pip` or `python`. A new dependency is added with `uv add <pkg>==<ver>`,
  **and** the same pin is added to `requirements.txt` in the same change. The assignment asks for
  `requirements.txt`, so the two lists always stay identical.
- `data/train.txt` and `data/test.txt` hold alternating lines: a question, then its numeric answer.
  `data/test.txt` is the benchmark (100 pairs). It is never used for training, model selection or tuning.
  A validation split, when one is needed, is cut from `data/train.txt` with a fixed seed.

## Training must match evaluation

The evaluator sends one chat turn, `question + "\n" + ANSWER_INSTRUCTION`, through the tokenizer's chat
template with `add_generation_prompt=True`. It decodes greedily with `max_new_tokens=512` and scores the
last `\boxed{...}` against the answer as an exact `Decimal`. GRPO prompts are built the same way, by one
function in `src/data.py` that training and validation both call. The completion length during
training is capped at most at the evaluator's 512 tokens. Validation decodes greedily, like the evaluator.

The numbers in a report come from `evaluate_checkpoint` at its **default** settings (`batch_size=1`,
`seed=42`, `max_new_tokens=512`). Larger batches are only for quick checks and are labelled as such.
The untrained baseline is measured the same way.

## Code

One package, `src/`, imported as `src` (`from src.data import build_prompt`). One entry point.
Configuration is data, not code.

```
src/
  train.py        entry point: load config -> data -> model -> GRPOTrainer -> select and save checkpoint
  config.py       load YAML, apply CLI overrides, return a plain dict
  data.py         read the question/answer pairs, build prompts, seeded train/validation split
  rewards.py      GRPO reward functions (correctness via the evaluator's numeric_answer, format)
  model.py        load the base model and tokenizer, attach LoRA when the config asks for it
  validate.py     score checkpoints on the validation split, used to pick the submitted one
  evaluate.py     baseline and checkpoint test runs through the given evaluator, summary into results/
configs/*.yaml    hyperparameters of each run, diffable and citable
tests/            mirrors src/ (tests/test_rewards.py tests src/rewards.py)
scripts/          molab-side helpers: setup, data upload, pull back, package_submission.sh
docs/             report.tex -> report.pdf
results/          evaluator JSON output (gitignored, except the baseline and final runs the report cites)
runs/             checkpoints and logs (gitignored, scratch)
```

This is the target shape, not a list of empty files to create. A module appears when it is needed. A new
module or top-level directory is added to this tree in the same change.

```
uv sync --locked
uv run python -m src.train --config configs/grpo_lora.yaml
```

### Code style

The code is read by someone marking the assignment. It must be understandable without anyone explaining it.

- **Human-readable first.** Names say what a thing *is* (`question`, `target_text`, `max_new_tokens`).
  No single letters outside short loops, and no unexplained abbreviations.
- **Modular.** One module has one responsibility and one function does one job. A function is short
  enough to read without scrolling. Components connect through plain dicts, lists and tensors, so
  each one can be tested alone.
- **Modular is not layered.** No abstraction with only one caller, no base class with only one
  subclass, and no setting that nothing uses. The training loop reads top to bottom in one sitting.
- **Docstrings, never comments.** Every module, class and function has a Google-style docstring. It
  has a one-line description, `Args:` (with tensor shapes where relevant) and `Returns:`. Code has
  **no `#` comments**. If a line needs explaining, rename it or split it until it does not.
  ```python
  def build_prompt(question: str) -> list[dict[str, str]]:
      """Build the single-turn chat message the evaluator sends for a question.

      Args:
          question: the arithmetic question as written in the data file.

      Returns:
          A one-message chat list with the question and the answer instruction.
      """
      return [{"role": "user", "content": question + "\n" + ANSWER_INSTRUCTION}]
  ```
- **Type hints** on every signature. Plain types: str, int, float, list, dict, tensors.
- **No magic numbers.** A constant is a config field or a named `UPPER_CASE` module constant.
- **Explicit absolute imports**, never `import *`.
- **Fail loudly.** Check invariants with clear errors. No bare `except`, no swallowed exceptions and no
  silent fallbacks.
- **No hidden state.** No mutable globals. The seed and the device are passed in, not assumed.
- **Style is enforced.** `uv run ruff format` and `uv run ruff check` (config in `pyproject.toml`, line
  length 100) pass on every commit.
- **Dead code is deleted**, not commented out.

### Research rules

1. **Configs are the declared protocol.** Hyperparameters live in YAML. CLI flags can override any
   field, and every override is recorded in the run folder.
2. **Every run records its provenance** in `runs/<name>/`: the commit hash, a clean-tree check (a dirty
   tree stops the run), the resolved config and the evaluator's summary.
3. **Honesty rule.** A made-up example is allowed when it is labelled. A made-up result never is. A
   number in a report cites the run and the commit that produced it.

## Environment

**Compute runs on molab** (a hosted marimo notebook), driven through the `marimo-pair` skill's
`execute-code.sh`. The local machine holds the repo and the written record. The local GTX 1650 is used,
at most, for a short CPU or GPU smoke test, never for a reported number.

- **Code reaches molab only through GitHub** (`origin` = `github.com/ai-vaibhavv/llm-lu2`). Commit and push
  locally, then pull that exact commit on molab. Code edited on molab, or sent over the notebook
  connection, never produces a recorded number.
- **Results come back through the notebook connection** with `scripts/pull_back.sh`: evaluator JSON,
  logs, run metadata and the checkpoint that is handed in.
- **The sandbox is wiped when a session ends.** A molab session lives 12 h, so a run starts only if it
  can finish and be pulled back before then.
- **The notebook is a workspace, not an artifact.** The code of record is `src/` in git.
