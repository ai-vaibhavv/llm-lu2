"""Tests for src/rewards.py."""

from src.rewards import correctness_reward, format_reward


def reply(text):
    """Wrap text as a one-message assistant completion."""
    return [{"role": "assistant", "content": text}]


def test_correctness_follows_the_evaluator():
    """The last boxed number counts, compared as a Decimal."""
    texts = [
        "1 + 1 = 2, so \\boxed{2}",
        "\\boxed{2.0}",
        "\\boxed{3}",
        "It is 2.",
        "\\boxed{1} \\boxed{2}",
    ]
    rewards = correctness_reward([reply(t) for t in texts], answer=["2"] * len(texts))
    assert rewards == [1.0, 1.0, 0.0, 0.0, 1.0]


def test_format_wants_one_boxed_number():
    """One boxed number scores 1; no box, two boxes or a non-number score 0."""
    texts = ["\\boxed{-3.5}", "-3.5", "\\boxed{1} \\boxed{2}", "\\boxed{x + 1}"]
    assert format_reward([reply(t) for t in texts]) == [1.0, 0.0, 0.0, 0.0]
