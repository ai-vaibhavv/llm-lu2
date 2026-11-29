"""Sort an evaluator run's wrong answers into failure kinds, and compare it with the baseline."""

import argparse
import json
import re
from collections import Counter

from evaluate_checkpoint import numeric_answer
from src.rewards import BOXED

NUMBER = re.compile(r"(?<![\d.])[+-]?\d+(?:\.\d+)?")


def describe(record: dict, max_new_tokens: int) -> dict:
    """Add the question's phrasing, operand flags and failure kind to an evaluator record.

    Args:
        record: one entry of the evaluator JSON's "responses".
        max_new_tokens: the evaluator's output-token limit.

    Returns:
        The record with "template", "decimal", "negative", "large" and "failure" added.
    """
    operands = NUMBER.findall(record["question"])
    digits = max(len(re.sub(r"\D", "", operand)) for operand in operands)
    return {
        **record,
        "template": NUMBER.sub("N", record["question"]),
        "decimal": any("." in operand for operand in operands),
        "negative": any(operand.startswith("-") for operand in operands),
        "large": digits >= 7,
        "failure": failure_kind(record, max_new_tokens),
    }


def failure_kind(record: dict, max_new_tokens: int) -> str:
    """Name what went wrong in one response.

    Args:
        record: one entry of the evaluator JSON's "responses".
        max_new_tokens: the evaluator's output-token limit.

    Returns:
        One of "correct", "truncated", "no_box", "unreadable_box", "sign_error", "wrong_value".
    """
    response = record["raw_response"]
    if record["correct"]:
        return "correct"
    if record["generated_tokens"] >= max_new_tokens:
        return "truncated"
    if not BOXED.search(response):
        return "no_box"
    predicted = numeric_answer(response)
    if predicted is None:
        return "unreadable_box"
    if predicted == -numeric_answer(record["ground_truth"]):
        return "sign_error"
    return "wrong_value"


def load_run(path: str) -> list[dict]:
    """Read an evaluator JSON and describe every response in it.

    Args:
        path: evaluator output file.

    Returns:
        Described records in benchmark order.
    """
    with open(path) as file:
        run = json.load(file)
    return [describe(record, run["max_new_tokens"]) for record in run["responses"]]


def summary(records: list[dict]) -> str:
    """Write a run's failure counts and its accuracy per question group as Markdown.

    Args:
        records: described records of one run.

    Returns:
        Markdown text.
    """
    lines = ["## Failure kinds", ""]
    for kind, count in Counter(r["failure"] for r in records).most_common():
        lines.append(f"- {kind}: {count}")
    for key in ["decimal", "negative", "large", "template"]:
        lines += ["", f"## Accuracy by {key}", "", "| value | correct | total |", "|---|---|---|"]
        totals = Counter(str(r[key]) for r in records)
        correct = Counter(str(r[key]) for r in records if r["correct"])
        lines += [f"| {value} | {correct[value]} | {totals[value]} |" for value in sorted(totals)]
    return "\n".join(lines) + "\n"


def comparison(before: list[dict], after: list[dict]) -> str:
    """List the questions training fixed, broke, or left wrong, as Markdown.

    Args:
        before: described baseline records.
        after: described trained records, same questions in the same order.

    Returns:
        Markdown text.
    """
    groups = {"fixed": [], "broken": [], "still_wrong": [], "kept": []}
    names = {(False, True): "fixed", (True, False): "broken", (False, False): "still_wrong"}
    for old, new in zip(before, after):
        groups[names.get((old["correct"], new["correct"]), "kept")].append(
            f"{new['question']} | truth {new['ground_truth']} | "
            f"before {old['prediction']!r} ({old['failure']}) | "
            f"after {new['prediction']!r} ({new['failure']})"
        )
    lines = ["## Before vs after", ""] + [f"- {name}: {len(qs)}" for name, qs in groups.items()]
    for name in ["fixed", "broken", "still_wrong"]:
        lines += ["", f"### {name}", ""] + [f"- {question}" for question in groups[name]]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", help="evaluator JSON to analyse")
    parser.add_argument("--baseline", help="baseline evaluator JSON to compare against")
    parser.add_argument("--output", required=True, help="Markdown file to write")
    args = parser.parse_args()
    run = load_run(args.run)
    report = summary(run)
    if args.baseline:
        report += "\n" + comparison(load_run(args.baseline), run)
    with open(args.output, "w") as file:
        file.write(report)
    print(f"Failure report written to {args.output}")
