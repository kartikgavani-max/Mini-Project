from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader

from .config import resolve_project_path
from .data import HAM10000Dataset, image_transforms
from .metrics import classification_metrics, save_confusion_matrix
from .training import _forward, load_checkpoint_model
from .utils import get_device, save_json


def apply_controlled_missingness(
    frame: pd.DataFrame,
    columns: list[str],
    probability: float,
    seed: int,
) -> tuple[pd.DataFrame, dict[str, int]]:
    if not 0.0 <= probability <= 1.0:
        raise ValueError("Missingness probability must be between 0 and 1")
    masked = frame.copy()
    rng = np.random.default_rng(seed)
    counts = {}
    for column in columns:
        mask = rng.random(len(masked)) < probability
        masked.loc[mask, column] = np.nan
        counts[column] = int(mask.sum())
    return masked, counts


def evaluate_checkpoint(
    checkpoint_path: str | Path,
    split_csv: str | Path,
    missing_probability: float = 0.0,
    output_stem: str | None = None,
) -> dict[str, Any]:
    device = get_device()
    model, checkpoint = load_checkpoint_model(checkpoint_path, device=device)
    config = checkpoint["config"]
    model_type = checkpoint["model_type"]
    class_codes = tuple(checkpoint["class_codes"])
    frame = pd.read_csv(split_csv)

    metadata_matrix = None
    missing_counts: dict[str, int] = {}
    if model_type != "image":
        metadata_columns = list(config["data"]["metadata_columns"])
        masked_frame, missing_counts = apply_controlled_missingness(
            frame,
            metadata_columns,
            missing_probability,
            int(config["project"]["seed"]) + 1000,
        )
        checkpoint_dir = Path(checkpoint_path).resolve().parent
        recorded_path = checkpoint.get("metadata_preprocessor")
        preprocessor_path = Path(recorded_path) if recorded_path else checkpoint_dir / f"{model_type}_metadata_preprocessor.joblib"
        if not preprocessor_path.is_absolute():
            preprocessor_path = checkpoint_dir / preprocessor_path
        if not preprocessor_path.exists():
            raise FileNotFoundError(f"Metadata preprocessor not found: {preprocessor_path}")
        processor = joblib.load(preprocessor_path)
        metadata_matrix = np.asarray(
            processor.transform(masked_frame[metadata_columns]), dtype=np.float32
        )

    dataset = HAM10000Dataset(
        frame,
        class_codes=class_codes,
        transform=image_transforms(int(config["model"]["image_size"]), training=False),
        metadata_matrix=metadata_matrix,
        load_image=model_type != "metadata",
    )
    loader = DataLoader(
        dataset,
        batch_size=int(config["training"]["batch_size"]),
        shuffle=False,
        num_workers=int(config["training"]["num_workers"]),
    )
    criterion = nn.CrossEntropyLoss()
    all_targets: list[np.ndarray] = []
    all_predictions: list[np.ndarray] = []
    all_probabilities: list[np.ndarray] = []
    losses = []
    image_ids: list[str] = []
    lesion_ids: list[str] = []
    model.eval()
    with torch.inference_mode():
        for batch in loader:
            targets = batch["label"].to(device)
            logits = _forward(model, batch, model_type, device)
            probabilities = torch.softmax(logits, dim=1)
            losses.append(float(criterion(logits, targets).cpu()))
            all_targets.append(targets.cpu().numpy())
            all_predictions.append(probabilities.argmax(dim=1).cpu().numpy())
            all_probabilities.append(probabilities.cpu().numpy())
            image_ids.extend(batch["image_id"])
            lesion_ids.extend(batch["lesion_id"])

    targets = np.concatenate(all_targets)
    predictions = np.concatenate(all_predictions)
    probabilities = np.concatenate(all_probabilities)
    metrics = classification_metrics(targets, predictions, class_codes)
    metrics["loss"] = float(np.mean(losses))
    metrics["model_type"] = model_type
    metrics["checkpoint"] = str(Path(checkpoint_path).resolve())
    metrics["split_csv"] = str(Path(split_csv).resolve())
    metrics["controlled_missing_probability"] = float(missing_probability)
    metrics["controlled_missing_counts"] = missing_counts

    predictions_dir = resolve_project_path(config, config["paths"]["predictions_dir"])
    figures_dir = resolve_project_path(config, config["paths"]["figures_dir"])
    predictions_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)
    stem = output_stem or f"{model_type}_missing_{missing_probability:.2f}"
    output_frame = pd.DataFrame(
        {
            "image_id": image_ids,
            "lesion_id": lesion_ids,
            "target_index": targets,
            "target_code": [class_codes[index] for index in targets],
            "predicted_index": predictions,
            "predicted_code": [class_codes[index] for index in predictions],
        }
    )
    for index, code in enumerate(class_codes):
        output_frame[f"probability_{code}"] = probabilities[:, index]
    output_frame.to_csv(predictions_dir / f"predictions_{stem}.csv", index=False)
    save_json(metrics, predictions_dir / f"metrics_{stem}.json")
    save_confusion_matrix(
        targets,
        predictions,
        class_codes,
        figures_dir / f"confusion_matrix_{stem}.png",
    )
    return metrics


def run_missingness_sweep(
    checkpoint_path: str | Path,
    split_csv: str | Path,
    probabilities: list[float],
) -> pd.DataFrame:
    rows = []
    for probability in probabilities:
        metrics = evaluate_checkpoint(
            checkpoint_path,
            split_csv,
            missing_probability=probability,
            output_stem=f"missingness_{probability:.2f}",
        )
        rows.append(
            {
                "missing_probability": probability,
                "accuracy": metrics["accuracy"],
                "balanced_accuracy": metrics["balanced_accuracy"],
                "macro_f1": metrics["macro_f1"],
                "weighted_f1": metrics["weighted_f1"],
            }
        )
    return pd.DataFrame(rows)
