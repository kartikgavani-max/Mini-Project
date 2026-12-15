from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)


def classification_metrics(
    targets: np.ndarray,
    predictions: np.ndarray,
    class_codes: list[str] | tuple[str, ...],
) -> dict:
    report = classification_report(
        targets,
        predictions,
        labels=list(range(len(class_codes))),
        target_names=list(class_codes),
        output_dict=True,
        zero_division=0,
    )
    return {
        "accuracy": float(accuracy_score(targets, predictions)),
        "balanced_accuracy": float(balanced_accuracy_score(targets, predictions)),
        "macro_f1": float(f1_score(targets, predictions, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(targets, predictions, average="weighted", zero_division=0)),
        "classification_report": report,
        "confusion_matrix": confusion_matrix(
            targets, predictions, labels=list(range(len(class_codes)))
        ).tolist(),
    }


def save_confusion_matrix(
    targets: np.ndarray,
    predictions: np.ndarray,
    class_codes: list[str] | tuple[str, ...],
    output_path: str | Path,
) -> None:
    matrix = confusion_matrix(
        targets, predictions, labels=list(range(len(class_codes)))
    )
    figure, axis = plt.subplots(figsize=(8, 7))
    sns.heatmap(
        pd.DataFrame(matrix, index=class_codes, columns=class_codes),
        annot=True,
        fmt="d",
        cmap="Blues",
        cbar=False,
        ax=axis,
    )
    axis.set_xlabel("Predicted class")
    axis.set_ylabel("True class")
    axis.set_title("Confusion matrix")
    figure.tight_layout()
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=180)
    plt.close(figure)

