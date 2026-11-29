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

- [x] 1.1 Run `uv run python -m src.evaluate --name baseline` on molab (`f9a1cab`, RTX PRO 6000)
- [x] 1.2 Pulled back `results/baseline/2026-11-29_163018_079034.json` (sha256 `03fd1e31…3dc0`), committed `0b24b91`
- [x] 1.3 Baseline accuracy: **30.00 % (30/100)**, total tokens 29,276, 207 s
- [ ] 1.4 Re-run once to confirm greedy decoding repeats the same accuracy (…/100)

## 2. Baseline failure analysis (assignment §5, Brief analysis)

- [x] 2.1 `uv run python -m src.failures results/baseline/2026-11-29_163018_079034.json --output results/baseline/failures.md`
- [x] 2.2 Failure kinds (70 wrong): wrong_value 46, no_box 14, truncated 5, sign_error 4, unreadable_box 1
- [x] 2.3 Accuracy split: decimal 19/71 vs integer-only 11/29; any negative 27/83 vs none 3/17; 7+ digit
      operand 18/64 vs smaller 12/36. Operand size and decimals do not explain the failures; see 2.4
- [x] 2.4 Read all 70 wrong responses by hand; observations below
- [ ] 2.5 Same analysis on a fixed 200-pair validation subset of `train.txt` (seed 42), so later changes
      are judged off the test set

Observations (baseline, all 70 wrong responses read by hand):

- **Length predicts failure.** Accuracy by generated tokens: 0-127: 9/29, 128-255: 13/29, 256-383: 7/30,
  384-512: 1/12. Median length is 186 tokens when correct, 244 when wrong. 5 answers hit the 512 cap.
- **Column arithmetic fails.** 24 responses lay the sum out in a LaTeX `array` and go digit by digit;
  4/24 are correct. The digit-by-digit steps lose carries and misalign decimals (e.g. 663536 + 18966 ->
  672492; 115116.4 + 3.2 -> 115116.42).
- **Right number, no box (5).** The correct value is written in the text but not boxed (e.g. "Sum 56 and
  1073321." -> "= 1073377" with no box). The format reward targets exactly this.
- **Bare expressions misread.** `-0.12395653181+-5` is read as "±"; `-15452.3337 - -2` and
  `-4550218.41 - -13` are described as "two numbers" and never computed.
- **Sign semantics.** "difference between a and b" and "distance" are answered as a - b (negative), where
  the data wants |a - b| (-170 vs 0.153475 -> -170.153475). "a less than b" is computed as a - b instead
  of b - a. Statements like "adding two negative numbers results in a positive number" appear next to
  correct-looking working.
- **Off-by-one-digit errors in large integers.** 254 less than 9510872 -> 9510617; -126 + 55695 -> 55579;
  -10136 + -56 -> -10292. These are single carry errors in otherwise correct short answers.
- **Decimals dropped or ignored.** 112973.3135 + 0.4 -> 112973.3135; 0.0210944 + 772.99 -> "approximately
  773.00"; Add 0.24 and -181501574 -> -181501574.
- **Number formatting.** Thousands separators inside the box (`-10,797,908,2.6`) make the answer unreadable.
- **Working claims that do not match the question** ("two negative numbers" when one is positive) appear in
  several long answers before the error.

Decisions taken from this:
- `max_completion_length` 512, the evaluator's limit: a 256 cap would truncate 42 % of baseline answers.
- Keep the 0.2 format reward: 14 no-box failures, 5 of them with the right number in the text.

## 3. GRPO implementation (assignment §3)

- [ ] 3.1 Read the DeepSeekMath GRPO section and the TRL `GRPOTrainer` docs for trl 1.17.1: loss, KL
      (`beta`), group size, advantage normalization, `max_completion_length`
- [x] 3.2 Reward design: correctness 1.0 (evaluator's `numeric_answer`, exact Decimal) + format 0.2 (exactly one
      boxed readable number). No partial credit for close numbers, no length penalty (KL + 512 cap instead)
- [x] 3.3 LoRA r=16, alpha=32, dropout 0.05, all attention and MLP projections
- [x] 3.4 `src/train.py`, `src/validate.py`, `configs/grpo_lora.yaml`; seed 42 for split, prompt sample and TRL (`0b24b91`)
- [x] 3.5 Validation split from `train.txt` only (200 pairs, seed 42); 8,000 training prompts sampled from the rest
- [x] 3.6 Validation = the given `evaluate()` on the held-out 200 (greedy, batch 50, ranking only) at step 0
      and every save (50 steps); best step copied to `runs/<name>/best/`, ties to the earlier step
- [x] 3.7 Smoke run (4 steps, 64 prompts) on molab: 18.6 s/step, rewards logged (correctness 0.24, format 0.74),
      validation 33.5 % at step 0; `best/` has adapter (base = Qwen/Qwen2.5-0.5B-Instruct) + tokenizer and loads
      in the unmodified `evaluate_checkpoint()` (checked on 10 validation pairs, not on test)

## 4. Training

Submitted run (user, 2026-11-29, changed): **`grpo-lora-lr3e-4`, step 200**, the highest validation accuracy over both
runs (80.0 %, 160/200, against 79.5 % for `grpo-lora` step 200; one question apart, inside the ~2.9 pp validation
standard error). Order of events, for the record: `grpo-lora` step 200 was chosen first and scored on test (79.00 %);
the user then chose the 3e-4 run. This choice was committed **before** the 3e-4 test score existed, and its test
score is reported whatever it is. The report states that the 2e-5 run was also scored on test.

- [x] 4.1 Throughput. Generation is ~10 s of each step: 128 completions x 512 tokens take 10.2 s with the KV
      cache (112.5 s without; static cache + compile 10.3 s, no gain). vLLM needs torch 2.14, which conflicts
      with the pinned torch 2.15.0, so it is not used. Two runs at once: 38 s/step each without MPS, 28.7 s/step
      each with CUDA MPS. Gradient checkpointing off (`055aa69`)
- [x] 4.2 Budget set (user, 2026-11-29): 8 prompts x 8 completions per update, 200 steps, 1,600 prompts (12,800
      completions), validation every 25 steps. A 500-step x 16-prompt run (`lr2e-5`, `055aa69`) was stopped at step 29
      in favour of this. Run `grpo-lora` launched under MPS (`480a089`)
- [x] 4.2b Settings checked against DeepSeekMath §4.1-4.2 (arXiv 2402.03300): same loss normalization (Eq. 3,
      `loss_type: grpo`), group mean/std advantage (§4.1.2), k3 KL estimator in the loss (Eq. 4), beta 0.04,
      single update per exploration stage. Different: G 8 (paper 64), batch 64 (paper 1024), lr 2e-5 LoRA (paper
      1e-6 full fine-tuning of 7B), max length 512 (paper 1024, ours = evaluator limit), rule-based exact-match
      reward (paper: learned reward model). Clip epsilon is not stated in the paper; we use PPO's 0.2
- [x] 4.3 Reward and validation curves pulled back (`runs/grpo-lora`, 313 MB, sha256 `f0a362bc…5007`; commit `480a089`,
      clean tree, no overrides; 2,207 s training)
      `grpo-lora` (2e-5) validation: step 0 33.5 %, 25 66.5 %, 50 74.0 %, 75 78.0 %, 100 78.5 %, 125 78.0 %,
      150 79.0 %, 175 79.0 %, 200 79.5 %. Training correctness 0.19 -> ~0.75, format 0.59 -> 0.99, mean length
      192 -> ~115 tokens, clipped 4 % -> ~0 %, KL ~0.04. ~10 s/step under MPS
      `grpo-lora-lr3e-4` (exploration only) launched (`5737dd8`, code identical to `480a089`)
- [x] 4.4 Checkpoint selected by **validation accuracy** only: `grpo-lora-lr3e-4/checkpoint-200` (val 80.0 %, 160/200;
      run at `5737dd8`, clean tree, override `grpo.learning_rate=3e-4`). 3e-4 validation: 33.5, 63.5, 64.0, 62.5,
      60.0, 72.0, 76.5, 79.5, 80.0 % at steps 0-200 (dips to 60 % mid-run, recovers as the cosine schedule decays)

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
