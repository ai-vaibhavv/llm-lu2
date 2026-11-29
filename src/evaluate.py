"""Score the base model or a checkpoint on the test set with the provided evaluator."""

import argparse

from transformers import AutoModelForCausalLM, AutoTokenizer

from evaluate_checkpoint import DEFAULT_BENCHMARK, MODEL_ID, ROOT, evaluate, evaluate_checkpoint


def evaluate_baseline(results_dir: str) -> None:
    """Score the untrained base model with the provided evaluate() at its default settings.

    Args:
        results_dir: folder the evaluator writes its JSON into.
    """
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype="auto", device_map="auto")
    accuracy, tokens, seconds, correct, total = evaluate(
        DEFAULT_BENCHMARK, model, tokenizer, results_dir=results_dir
    )
    print(
        f"Baseline accuracy: {accuracy:.2%} ({correct}/{total}), tokens: {tokens}, {seconds:.0f}s"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="results/<name>/ receives the JSON")
    parser.add_argument("--checkpoint", help="checkpoint directory; leave out for the baseline")
    args = parser.parse_args()
    results_dir = ROOT / "results" / args.name
    if args.checkpoint:
        evaluate_checkpoint(args.checkpoint, results_dir=results_dir)
    else:
        evaluate_baseline(results_dir)
