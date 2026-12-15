from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_config(path: str | Path) -> dict[str, Any]:
    config_path = Path(path).resolve()
    with config_path.open("r", encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    if not isinstance(config, dict):
        raise ValueError(f"Configuration must contain a mapping: {config_path}")
    config = deepcopy(config)
    config["_config_path"] = str(config_path)
    config["_project_root"] = str(project_root())
    return config


def resolve_project_path(config: dict[str, Any], value: str | Path) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return Path(config["_project_root"]) / path


def ensure_output_directories(config: dict[str, Any]) -> None:
    for key in (
        "processed_dir",
        "splits_dir",
        "checkpoints_dir",
        "predictions_dir",
        "figures_dir",
        "logs_dir",
    ):
        resolve_project_path(config, config["paths"][key]).mkdir(parents=True, exist_ok=True)

