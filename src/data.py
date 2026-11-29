"""Read the arithmetic question-answer pairs and turn them into GRPO prompts."""

import random

from datasets import Dataset

from evaluate_checkpoint import ANSWER_INSTRUCTION


def read_pairs(path: str) -> list[dict]:
    """Read a file of alternating question and answer lines.

    Args:
        path: data file, a question on each odd line and its answer on the next.

    Returns:
        A list of {"question", "answer"} dicts in file order.
    """
    with open(path) as file:
        lines = file.read().splitlines()
    return [{"question": q, "answer": a} for q, a in zip(lines[0::2], lines[1::2])]


def build_prompt(question: str) -> list[dict]:
    """Build the chat message the evaluator sends for a question.

    Args:
        question: the question as written in the data file.

    Returns:
        A one-message chat with the question and the evaluator's answer instruction.
    """
    return [{"role": "user", "content": question + "\n" + ANSWER_INSTRUCTION}]


def split_train_validation(pairs: list[dict], validation_size: int, seed: int) -> tuple[list, list]:
    """Shuffle the pairs with a fixed seed and hold some out for validation.

    Args:
        pairs: all training pairs.
        validation_size: how many pairs to hold out.
        seed: seed of the shuffle.

    Returns:
        (train, validation) pair lists.
    """
    shuffled = pairs.copy()
    random.Random(seed).shuffle(shuffled)
    return shuffled[validation_size:], shuffled[:validation_size]


def to_grpo_dataset(pairs: list[dict]) -> Dataset:
    """Turn pairs into the conversational dataset GRPOTrainer reads.

    Args:
        pairs: question-answer pairs.

    Returns:
        A Dataset with a "prompt" chat column and an "answer" column for the rewards.
    """
    prompts = [build_prompt(pair["question"]) for pair in pairs]
    answers = [pair["answer"] for pair in pairs]
    return Dataset.from_dict({"prompt": prompts, "answer": answers})
