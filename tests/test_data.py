"""Tests for src/data.py."""

from evaluate_checkpoint import ANSWER_INSTRUCTION, DEFAULT_BENCHMARK
from src.data import build_prompt, read_pairs, split_train_validation, to_grpo_dataset


def test_reads_the_hundred_test_pairs():
    """The benchmark holds 100 pairs, read in file order."""
    pairs = read_pairs(DEFAULT_BENCHMARK)
    assert len(pairs) == 100
    assert pairs[0] == {"question": "Work out -0.05 - -14.25507947.", "answer": "14.20507947"}


def test_prompt_matches_the_evaluator():
    """The training prompt is the evaluator's prompt, character for character."""
    expected = [{"role": "user", "content": "What is 1 + 1?\n" + ANSWER_INSTRUCTION}]
    assert build_prompt("What is 1 + 1?") == expected


def test_split_is_disjoint_and_repeatable():
    """Every pair lands on exactly one side, and the same seed gives the same split."""
    pairs = [{"question": str(i), "answer": str(i)} for i in range(50)]
    train, validation = split_train_validation(pairs, 10, seed=0)
    assert len(train) == 40 and len(validation) == 10
    assert sorted(p["question"] for p in train + validation) == sorted(p["question"] for p in pairs)
    assert split_train_validation(pairs, 10, seed=0) == (train, validation)


def test_grpo_dataset_columns():
    """The dataset carries the chat prompt and the answer the rewards read."""
    dataset = to_grpo_dataset([{"question": "What is 1 + 1?", "answer": "2"}])
    assert dataset.column_names == ["prompt", "answer"]
    assert dataset[0]["answer"] == "2"
