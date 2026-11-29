"""Train Qwen2.5-0.5B-Instruct with GRPO on the arithmetic pairs and keep the best checkpoint."""

import argparse
import json
import random
import subprocess

from peft import LoraConfig
from transformers import AutoTokenizer
from trl import GRPOConfig, GRPOTrainer

from evaluate_checkpoint import MODEL_ID, ROOT
from src.config import load_config
from src.data import read_pairs, split_train_validation, to_grpo_dataset
from src.rewards import correctness_reward, format_reward
from src.validate import ValidationCallback, keep_best


def write_provenance(run_dir, config: dict, overrides: list[str]) -> None:
    """Record the commit, whether the tree was clean, the config and the overrides.

    Args:
        run_dir: the run folder.
        config: the resolved config.
        overrides: the command-line overrides as given.
    """
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT)
    status = subprocess.run(
        ["git", "status", "--porcelain"], capture_output=True, text=True, cwd=ROOT
    )
    meta = {
        "commit": commit.stdout.strip(),
        "clean_tree": status.stdout.strip() == "",
        "overrides": overrides,
        "config": config,
    }
    with open(run_dir / "meta.json", "w") as file:
        json.dump(meta, file, indent=2)


def write_pairs(pairs: list[dict], path) -> None:
    """Write pairs in the benchmark's alternating question/answer line format.

    Args:
        pairs: question-answer pairs.
        path: file to write.
    """
    with open(path, "w") as file:
        file.writelines(f"{pair['question']}\n{pair['answer']}\n" for pair in pairs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, help="YAML config")
    parser.add_argument("--name", required=True, help="run folder name under runs/")
    parser.add_argument(
        "--set", nargs="*", default=[], help="overrides like grpo.learning_rate=3e-4"
    )
    args = parser.parse_args()

    config = load_config(args.config, args.set)
    run_dir = ROOT / "runs" / args.name
    run_dir.mkdir(parents=True)
    write_provenance(run_dir, config, args.set)

    data = config["data"]
    pairs = read_pairs(ROOT / data["train_file"])
    train, validation = split_train_validation(pairs, data["validation_size"], data["seed"])
    train = random.Random(data["seed"]).sample(train, data["train_prompts"])
    write_pairs(validation, run_dir / "validation.txt")

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    trainer = GRPOTrainer(
        model=MODEL_ID,
        reward_funcs=[correctness_reward, format_reward],
        args=GRPOConfig(output_dir=str(run_dir), **config["grpo"]),
        train_dataset=to_grpo_dataset(train),
        processing_class=tokenizer,
        peft_config=LoraConfig(task_type="CAUSAL_LM", **config["lora"]),
        callbacks=[
            ValidationCallback(
                run_dir / "validation.txt", run_dir, tokenizer, config["validation"]["batch_size"]
            )
        ],
    )
    trainer.train()
    best = keep_best(run_dir)
    print(f"Best checkpoint: step {best['step']}, validation accuracy {best['accuracy']:.2%}")
