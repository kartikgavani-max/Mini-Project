from __future__ import annotations

import runpy

from .config import project_root


def _run_script(name: str) -> None:
    runpy.run_path(str(project_root() / "scripts" / name), run_name="__main__")


def audit_main() -> None:
    _run_script("audit_dataset.py")


def split_main() -> None:
    _run_script("create_splits.py")


def train_main() -> None:
    _run_script("train_model.py")


def evaluate_main() -> None:
    _run_script("evaluate_model.py")
