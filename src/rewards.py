"""GRPO rewards, scoring answers the same way the provided evaluator does."""

import re

from evaluate_checkpoint import numeric_answer

BOXED = re.compile(r"\\boxed\{([^{}]*)\}")


def is_correct(text: str, answer: str) -> bool:
    """Check whether the response's final number equals the answer, as the evaluator does.

    Args:
        text: model response.
        answer: ground-truth answer.

    Returns:
        True if the numbers are equal as Decimals.
    """
    predicted = numeric_answer(text)
    return predicted is not None and predicted == numeric_answer(answer)


def correctness_reward(completions: list, answer: list[str], **kwargs) -> list[float]:
    """Give 1 for a correct final answer and 0 otherwise.

    Args:
        completions: sampled chat completions, each a list ending with the assistant message.
        answer: ground-truth answer for each completion's prompt.
        **kwargs: other dataset columns GRPOTrainer passes in, unused.

    Returns:
        One reward per completion.
    """
    return [float(is_correct(c[-1]["content"], a)) for c, a in zip(completions, answer)]


def format_reward(completions: list, **kwargs) -> list[float]:
    """Give 1 for exactly one boxed answer holding a plain number and 0 otherwise.

    Args:
        completions: sampled chat completions, each a list ending with the assistant message.
        **kwargs: dataset columns GRPOTrainer passes in, unused.

    Returns:
        One reward per completion.
    """
    texts = [c[-1]["content"] for c in completions]
    return [float(len(BOXED.findall(t)) == 1 and numeric_answer(t) is not None) for t in texts]
