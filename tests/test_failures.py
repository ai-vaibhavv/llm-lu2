"""Tests for src/failures.py."""

from src.failures import comparison, describe


def record(response, correct, tokens=20):
    """Build an evaluator record for "What is -2 + 1.5?" (truth -0.5)."""
    return {
        "question": "What is -2 + 1.5?",
        "prediction": response,
        "ground_truth": "-0.5",
        "correct": correct,
        "raw_response": response,
        "generated_tokens": tokens,
    }


def test_describe_names_the_failure():
    """Each way of being wrong gets its own name, and the phrasing hides the numbers."""
    cases = {
        "correct": record("\\boxed{-0.5}", True),
        "truncated": record("still going", False, tokens=512),
        "no_box": record("-0.4", False),
        "sign_error": record("\\boxed{0.5}", False),
        "wrong_value": record("\\boxed{0.4}", False),
    }
    for kind, case in cases.items():
        assert describe(case, 512)["failure"] == kind
    assert describe(cases["correct"], 512)["template"] == "What is N + N?"


def test_comparison_counts_fixed_and_broken():
    """Wrong before and right after is fixed; the reverse is broken."""
    before = [
        describe(record("\\boxed{0}", False), 512),
        describe(record("\\boxed{-0.5}", True), 512),
    ]
    after = [
        describe(record("\\boxed{-0.5}", True), 512),
        describe(record("\\boxed{1}", False), 512),
    ]
    report = comparison(before, after)
    assert "- fixed: 1" in report and "- broken: 1" in report


def test_operator_without_spaces_is_not_a_sign():
    """In "4+-5" the + is the operator and only -5 is negative; in "3-5" nothing is."""
    question = {**record("\\boxed{-1}", True), "question": "4+-5"}
    assert describe(question, 512)["template"] == "N+N"
    assert describe({**question, "question": "3-5"}, 512)["negative"] is False
