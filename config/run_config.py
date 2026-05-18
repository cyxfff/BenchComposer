#!/usr/bin/env python3

from pathlib import Path
import tomllib


DEFAULT_RUN_CONFIG = Path(__file__).with_name("run_config.toml")


def load_run_config(path=None):
    config_path = Path(path).expanduser() if path else DEFAULT_RUN_CONFIG
    if not config_path.is_absolute():
        config_path = Path.cwd() / config_path
    if not config_path.exists():
        return {}
    with config_path.open("rb") as handle:
        return tomllib.load(handle)


def run_config_section(config, name):
    section = config.get(name, {})
    if not isinstance(section, dict):
        raise TypeError(f"config section [{name}] must be a table")
    return section


def optional_int(value):
    if value in (None, "", -1):
        return None
    return int(value)


def optional_str(value):
    if value in (None, ""):
        return None
    return str(value)


def list_text(value, sep=","):
    if value in (None, ""):
        return ""
    if isinstance(value, (list, tuple)):
        return sep.join(str(item) for item in value)
    return str(value)
