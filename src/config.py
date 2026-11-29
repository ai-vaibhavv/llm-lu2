"""Load a run configuration from YAML and apply command-line overrides."""

import yaml


def load_config(path: str, overrides: list[str]) -> dict:
    """Read a YAML config and apply dotted key=value overrides to it.

    Args:
        path: YAML config file.
        overrides: strings like "training.learning_rate=1e-5", each converted to the type
            of the value it replaces (YAML alone reads 1e-5 as a string).

    Returns:
        The config as a nested dict.
    """
    with open(path) as file:
        config = yaml.safe_load(file)
    for override in overrides:
        key, value = override.split("=", 1)
        *sections, field = key.split(".")
        section = config
        for name in sections:
            section = section[name]
        section[field] = type(section[field])(yaml.safe_load(value))
    return config
