"""Draw the report figure: training curves and test failure kinds before and after GRPO."""

import argparse
import json
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt

from src.failures import load_run

KINDS = ["correct", "wrong_value", "no_box", "sign_error", "truncated", "unreadable_box"]
LABELS = {
    "correct": "correct",
    "wrong_value": "wrong",
    "no_box": "no box",
    "sign_error": "sign",
    "truncated": "trunc.",
    "unreadable_box": "unread.",
}
BLUE = "#0F4D92"
GREY = "#767676"
RED = "#B64342"


def training_history(run_dir: Path) -> list[dict]:
    """Read the logged training metrics of a run from its last checkpoint.

    Args:
        run_dir: run folder with checkpoint-<step>/trainer_state.json files.

    Returns:
        The log entries that carry rewards, in step order.
    """
    states = sorted(
        run_dir.glob("checkpoint-*/trainer_state.json"), key=lambda p: int(p.parent.name[11:])
    )
    return [
        entry for entry in json.loads(states[-1].read_text())["log_history"] if "reward" in entry
    ]


def draw(run_dir: Path, baseline: Path, final: Path, output: Path) -> None:
    """Draw the three panels and save them as PDF and PNG.

    Args:
        run_dir: the submitted run's folder.
        baseline: evaluator JSON of the base model on the test set.
        final: evaluator JSON of the selected checkpoint on the test set.
        output: path without extension for the figure files.
    """
    plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.linewidth": 0.8})
    history = training_history(run_dir)
    validation = [
        json.loads(line) for line in (run_dir / "validation.jsonl").read_text().splitlines()
    ]
    before, after = load_run(baseline), load_run(final)
    final_accuracy = sum(r["correct"] for r in after) / len(after)

    figure, (accuracy, length, kinds) = plt.subplots(
        1, 3, figsize=(7.1, 1.55), layout="constrained"
    )

    steps = [h["step"] for h in history]
    accuracy.plot(
        [v["step"] for v in validation],
        [100 * v["accuracy"] for v in validation],
        "o-",
        color=BLUE,
        markersize=3,
        label="validation",
    )
    accuracy.plot(
        steps,
        [100 * h["rewards/correctness_reward/mean"] for h in history],
        color=GREY,
        linewidth=0.8,
        label="train reward",
    )
    accuracy.axhline(
        100 * sum(r["correct"] for r in before) / len(before),
        color=RED,
        linestyle="--",
        linewidth=0.8,
        label="test, base",
    )
    accuracy.plot(
        [validation[-1]["step"]],
        [100 * final_accuracy],
        "*",
        color=RED,
        markersize=8,
        label="test, GRPO",
    )
    accuracy.set(xlabel="GRPO step", ylabel="accuracy (%)", ylim=(0, 125), title="(a) accuracy")
    accuracy.set_yticks([0, 25, 50, 75, 100])
    accuracy.legend(fontsize=5.5, loc="upper left", ncol=2, frameon=False)

    length.plot(steps, [h["completions/mean_length"] for h in history], color=BLUE)
    length.set(xlabel="GRPO step", ylabel="tokens", title="(b) mean completion length")
    length.set_ylim(bottom=0)

    counts_before = Counter(r["failure"] for r in before)
    counts_after = Counter(r["failure"] for r in after)
    positions = range(len(KINDS))
    kinds.bar(
        [p - 0.2 for p in positions],
        [counts_before[k] for k in KINDS],
        0.4,
        color=GREY,
        edgecolor="black",
        linewidth=0.5,
        label="base",
    )
    kinds.bar(
        [p + 0.2 for p in positions],
        [counts_after[k] for k in KINDS],
        0.4,
        color=BLUE,
        edgecolor="black",
        linewidth=0.5,
        label="GRPO",
    )
    kinds.set_xticks(list(positions), [LABELS[k] for k in KINDS], rotation=25, ha="right")
    kinds.set(ylabel="test questions", title="(c) test outcomes")
    kinds.legend(fontsize=6, frameon=False)

    for axis in (accuracy, length, kinds):
        axis.spines[["top", "right"]].set_visible(False)
    figure.savefig(output.with_suffix(".pdf"))
    figure.savefig(output.with_suffix(".png"), dpi=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=Path, help="run folder, e.g. runs/grpo-lora")
    parser.add_argument("--baseline", required=True, type=Path, help="baseline evaluator JSON")
    parser.add_argument("--final", required=True, type=Path, help="final evaluator JSON")
    parser.add_argument("--output", required=True, type=Path, help="figure path without extension")
    args = parser.parse_args()
    draw(args.run, args.baseline, args.final, args.output)
