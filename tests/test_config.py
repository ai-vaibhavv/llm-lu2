"""Tests for src/config.py."""

from src.config import load_config


def test_override_replaces_a_nested_value(tmp_path):
    """A dotted override is parsed as YAML and set in its section."""
    path = tmp_path / "config.yaml"
    path.write_text("training:\n  learning_rate: 1.0e-6\n  seed: 42\n")
    config = load_config(path, ["training.learning_rate=2e-5"])
    assert config["training"] == {"learning_rate": 2e-5, "seed": 42}
