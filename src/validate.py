"""Score saved checkpoints on the validation split and pick the best one."""

import json
import shutil
from pathlib import Path

from transformers import TrainerCallback

from evaluate_checkpoint import evaluate


class ValidationCallback(TrainerCallback):
    """Run the provided evaluator on the validation split at the start and after every save."""

    def __init__(self, validation_file: Path, run_dir: Path, tokenizer, batch_size: int):
        """Keep what each validation pass needs.

        Args:
            validation_file: validation pairs in the benchmark's question/answer line format.
            run_dir: the run folder; scores go to validation.jsonl, evaluator JSON to validation/.
            tokenizer: the trainer's tokenizer.
            batch_size: evaluator batch size, larger than its default because this only ranks steps.
        """
        self.validation_file = validation_file
        self.run_dir = run_dir
        self.tokenizer = tokenizer
        self.batch_size = batch_size

    def score(self, model, step: int) -> None:
        """Greedy-decode the validation split and append its accuracy to validation.jsonl.

        Args:
            model: the policy being trained.
            step: the global training step.
        """
        accuracy, tokens, seconds, correct, total = evaluate(
            self.validation_file,
            model,
            self.tokenizer,
            results_dir=self.run_dir / "validation" / f"step-{step}",
            batch_size=self.batch_size,
        )
        model.train()
        with open(self.run_dir / "validation.jsonl", "a") as file:
            line = {"step": step, "accuracy": accuracy, "correct": correct, "total": total}
            file.write(json.dumps(line | {"tokens": tokens, "seconds": seconds}) + "\n")

    def on_train_begin(self, args, state, control, model=None, **kwargs):
        """Score the untrained policy, so step 0 is a reference point."""
        self.score(model, 0)

    def on_save(self, args, state, control, model=None, **kwargs):
        """Score the checkpoint that was just saved."""
        self.score(model, state.global_step)


def keep_best(run_dir: Path) -> dict:
    """Copy the checkpoint with the best validation accuracy to run_dir/best.

    Ties go to the earlier step, which is closer to the base model.

    Args:
        run_dir: the run folder with validation.jsonl and checkpoint-<step>/ folders.

    Returns:
        The validation.jsonl line of the chosen step.
    """
    with open(run_dir / "validation.jsonl") as file:
        scores = [json.loads(line) for line in file if json.loads(line)["step"] > 0]
    best = max(scores, key=lambda score: (score["accuracy"], -score["step"]))
    shutil.copytree(run_dir / f"checkpoint-{best['step']}", run_dir / "best", dirs_exist_ok=True)
    with open(run_dir / "best" / "selection.json", "w") as file:
        json.dump(best, file, indent=2)
    return best
