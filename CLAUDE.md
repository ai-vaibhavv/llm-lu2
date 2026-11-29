# LLM LU4: working rules

Fine-tune `Qwen/Qwen2.5-0.5B-Instruct` to answer the arithmetic questions in `data/` and evaluate it with
the provided `evaluate_checkpoint.py`. The molab start-of-session and end-of-session checklist is `MOLAB.md`.

## Given files are fixed

- `evaluate_checkpoint.py` is the assignment's evaluator. It is **never edited**. Our code imports
  `evaluate`, `evaluate_checkpoint`, `ANSWER_INSTRUCTION` and `MODEL_ID` from it.
- `requirements.txt` is the locked stack (Python 3.13). A package that is not listed is added there in
  the same change that first imports it.
- `data/train.txt` and `data/test.txt` hold alternating lines: a question, then its numeric answer.
  `data/test.txt` is the benchmark (100 pairs). It is never used for training, model selection or tuning.
  A validation split, when one is needed, is cut from `data/train.txt` with a fixed seed.

## Training must match evaluation

The evaluator sends one chat turn, `question + "\n" + ANSWER_INSTRUCTION`, through the tokenizer's chat
template with `add_generation_prompt=True`. It decodes greedily with `max_new_tokens=512` and scores the
last `\boxed{...}` against the answer as an exact `Decimal`. Training examples use the same prompt, and
the target ends in `\boxed{<answer>}`. The prompt is built by one function in `src/data.py`, which both
training and our evaluation wrapper call.

The numbers in a report come from `evaluate_checkpoint` at its **default** settings (`batch_size=1`,
`seed=42`, `max_new_tokens=512`). Larger batches are only for quick checks and are labelled as such.
The untrained baseline is measured the same way.

## Code

One package, `src/`, imported as `src` (`from src.data import build_prompt`). One entry point.
Configuration is data, not code.

```
src/
  train.py        entry point: load config -> data -> model -> train -> save checkpoint -> evaluate
  config.py       load YAML, apply CLI overrides, return a plain dict
  data.py         read the question/answer pairs, build prompts and targets, train/validation split
  model.py        load the base model and tokenizer, attach LoRA when the config asks for it
  evaluate.py     run the given evaluator on a checkpoint and write its summary into the run folder
configs/*.yaml    hyperparameters of each run, diffable and citable
tests/            mirrors src/ (tests/test_data.py tests src/data.py)
scripts/          molab-side helpers: setup, data upload, pull back
results/          evaluator JSON output (gitignored, except the runs a report cites)
runs/             checkpoints and logs (gitignored, scratch)
```

This is the target shape, not a list of empty files to create. A module appears when it is needed. A new
module or top-level directory is added to this tree in the same change.

```
python -m src.train --config configs/sft_lora.yaml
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
- **Style is enforced.** `ruff format` and `ruff check` (config in `pyproject.toml`, line length 100)
  pass on every commit.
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

- **Code reaches molab only through GitHub** (`origin` = `github.com/ai-vaibhavv/llm-lu4`). Commit and push
  locally, then pull that exact commit on molab. Code edited on molab, or sent over the notebook
  connection, never produces a recorded number.
- **Results come back through the notebook connection** with `scripts/pull_back.sh`: evaluator JSON,
  logs, run metadata and the checkpoint that is handed in.
- **The sandbox is wiped when a session ends.** A molab session lives 12 h, so a run starts only if it
  can finish and be pulled back before then.
- **The notebook is a workspace, not an artifact.** The code of record is `src/` in git.
