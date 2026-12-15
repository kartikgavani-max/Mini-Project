from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import torch
from sklearn.base import TransformerMixin
from torch import nn
from torch.utils.data import DataLoader
from tqdm import tqdm

from .config import resolve_project_path
from .constants import CLASS_CODES
from .data import (
    HAM10000Dataset,
    build_metadata_preprocessor,
    calculate_class_weights,
    image_transforms,
)
from .metrics import classification_metrics
from .models import build_model
from .utils import get_device, save_json, set_global_seed


class FocalLoss(nn.Module):
    def __init__(self, gamma: float = 2.0, weight: torch.Tensor | None = None) -> None:
        super().__init__()
        self.gamma = gamma
        self.cross_entropy = nn.CrossEntropyLoss(weight=weight, reduction="none")

    def forward(self, logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        ce = self.cross_entropy(logits, targets)
        probability = torch.exp(-ce)
        return (((1 - probability) ** self.gamma) * ce).mean()


def _load_splits(config: dict[str, Any]) -> dict[str, pd.DataFrame]:
    splits_dir = resolve_project_path(config, config["paths"]["splits_dir"])
    frames = {}
    for split in ("train", "validation", "test"):
        path = splits_dir / f"{split}.csv"
        if not path.exists():
            raise FileNotFoundError(f"Missing split file: {path}. Run scripts/create_splits.py")
        frames[split] = pd.read_csv(path)
    return frames


def _prepare_metadata(
    frames: dict[str, pd.DataFrame],
    config: dict[str, Any],
    output_path: Path,
) -> tuple[TransformerMixin, dict[str, np.ndarray]]:
    columns = config["data"]["metadata_columns"]
    processor = build_metadata_preprocessor(
        include_missing_indicators=bool(config["missingness"]["include_missing_indicators"])
    )
    processor.fit(frames["train"][columns])
    matrices = {
        split: np.asarray(processor.transform(frame[columns]), dtype=np.float32)
        for split, frame in frames.items()
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(processor, output_path)
    return processor, matrices


def _make_loaders(
    frames: dict[str, pd.DataFrame],
    metadata_matrices: dict[str, np.ndarray] | None,
    model_type: str,
    config: dict[str, Any],
) -> dict[str, DataLoader]:
    image_size = int(config["model"]["image_size"])
    load_image = model_type != "metadata"
    loaders = {}
    for split, frame in frames.items():
        dataset = HAM10000Dataset(
            frame,
            class_codes=config["data"]["classes"],
            transform=image_transforms(image_size, training=split == "train"),
            metadata_matrix=None if metadata_matrices is None else metadata_matrices[split],
            metadata_mask_probability=(
                float(config["missingness"]["metadata_mask_probability"])
                if split == "train" and model_type != "image"
                else 0.0
            ),
            seed=int(config["project"]["seed"]),
            load_image=load_image,
        )
        loaders[split] = DataLoader(
            dataset,
            batch_size=int(config["training"]["batch_size"]),
            shuffle=split == "train",
            # The metadata encoder uses BatchNorm; avoid a one-sample final
            # training batch while preserving every validation/test example.
            drop_last=split == "train",
            num_workers=int(config["training"]["num_workers"]),
            pin_memory=torch.cuda.is_available(),
        )
    return loaders


def _forward(model: nn.Module, batch: dict, model_type: str, device: torch.device):
    image = batch.get("image")
    metadata = batch.get("metadata")
    image = image.to(device) if image is not None else None
    metadata = metadata.to(device) if metadata is not None else None
    if model_type == "image":
        return model(image)
    if model_type == "metadata":
        return model(None, metadata)
    return model(image, metadata)


def _run_epoch(
    model: nn.Module,
    loader: DataLoader,
    criterion: nn.Module,
    device: torch.device,
    model_type: str,
    optimizer: torch.optim.Optimizer | None = None,
    amp: bool = False,
    scaler: torch.amp.GradScaler | None = None,
) -> tuple[float, np.ndarray, np.ndarray, np.ndarray]:
    training = optimizer is not None
    model.train(training)
    losses = []
    all_targets: list[np.ndarray] = []
    all_predictions: list[np.ndarray] = []
    all_probabilities: list[np.ndarray] = []
    context = torch.enable_grad() if training else torch.inference_mode()
    with context:
        for batch in tqdm(loader, leave=False, desc="train" if training else "evaluate"):
            targets = batch["label"].to(device)
            if training:
                optimizer.zero_grad(set_to_none=True)
            with torch.autocast(device_type=device.type, enabled=amp):
                logits = _forward(model, batch, model_type, device)
                loss = criterion(logits, targets)
            if training:
                if scaler is not None and amp:
                    scaler.scale(loss).backward()
                    scaler.step(optimizer)
                    scaler.update()
                else:
                    loss.backward()
                    optimizer.step()
            probabilities = torch.softmax(logits, dim=1)
            losses.append(float(loss.detach().cpu()))
            all_targets.append(targets.detach().cpu().numpy())
            all_predictions.append(probabilities.argmax(dim=1).detach().cpu().numpy())
            all_probabilities.append(probabilities.detach().cpu().numpy())
    return (
        float(np.mean(losses)),
        np.concatenate(all_targets),
        np.concatenate(all_predictions),
        np.concatenate(all_probabilities),
    )


def train_model(config: dict[str, Any], model_type: str) -> Path:
    if model_type not in {"image", "metadata", "multimodal"}:
        raise ValueError("model_type must be image, metadata, or multimodal")
    seed = int(config["project"]["seed"])
    set_global_seed(seed)
    frames = _load_splits(config)
    checkpoint_dir = resolve_project_path(config, config["paths"]["checkpoints_dir"])
    log_dir = resolve_project_path(config, config["paths"]["logs_dir"])
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)

    metadata_matrices = None
    metadata_dim = None
    tag = str(config["project"].get("run_tag", "")).strip()
    suffix = f"_{tag}" if tag else ""
    preprocessor_path = checkpoint_dir / f"{model_type}_metadata_preprocessor{suffix}.joblib"
    if model_type != "image":
        _, metadata_matrices = _prepare_metadata(frames, config, preprocessor_path)
        metadata_dim = int(metadata_matrices["train"].shape[1])

    loaders = _make_loaders(frames, metadata_matrices, model_type, config)
    class_codes = tuple(config["data"]["classes"])
    model = build_model(model_type, len(class_codes), metadata_dim, config)
    device = get_device()
    model.to(device)

    train_labels = [class_codes.index(code) for code in frames["train"]["dx"]]
    weights = None
    if config["training"]["class_weighting"] == "balanced":
        weights = calculate_class_weights(train_labels, len(class_codes)).to(device)
    loss_name = config["training"]["loss"]
    criterion: nn.Module
    if loss_name == "focal":
        criterion = FocalLoss(gamma=2.0, weight=weights)
    elif loss_name == "cross_entropy":
        criterion = nn.CrossEntropyLoss(weight=weights)
    else:
        raise ValueError(f"Unsupported loss: {loss_name}")

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(config["training"]["learning_rate"]),
        weight_decay=float(config["training"]["weight_decay"]),
    )
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="max", factor=0.5, patience=2
    )
    epochs = int(config["training"]["epochs"])
    patience = int(config["training"]["early_stopping_patience"])
    best_metric = float("-inf")
    stale_epochs = 0
    checkpoint_path = checkpoint_dir / f"best_{model_type}{suffix}.pt"
    history = []
    started = time.time()
    amp = bool(config["training"].get("amp", False)) and device.type == "cuda"
    scaler = torch.amp.GradScaler("cuda", enabled=amp)

    for epoch in range(1, epochs + 1):
        train_loss, train_targets, train_predictions, _ = _run_epoch(
            model, loaders["train"], criterion, device, model_type, optimizer, amp, scaler
        )
        val_loss, val_targets, val_predictions, _ = _run_epoch(
            model, loaders["validation"], criterion, device, model_type, amp=amp
        )
        train_metrics = classification_metrics(train_targets, train_predictions, class_codes)
        val_metrics = classification_metrics(val_targets, val_predictions, class_codes)
        scheduler.step(val_metrics["macro_f1"])
        row = {
            "epoch": epoch,
            "train_loss": train_loss,
            "validation_loss": val_loss,
            "train_macro_f1": train_metrics["macro_f1"],
            "validation_macro_f1": val_metrics["macro_f1"],
            "learning_rate": optimizer.param_groups[0]["lr"],
        }
        history.append(row)
        print(
            f"Epoch {epoch:02d}: train loss={train_loss:.4f}, val loss={val_loss:.4f}, "
            f"val macro F1={val_metrics['macro_f1']:.4f}"
        )
        if val_metrics["macro_f1"] > best_metric:
            best_metric = val_metrics["macro_f1"]
            stale_epochs = 0
            torch.save(
                {
                    "model_type": model_type,
                    "state_dict": model.state_dict(),
                    "metadata_dim": metadata_dim,
                    "class_codes": class_codes,
                    "config": config,
                    "best_validation_macro_f1": best_metric,
                    "epoch": epoch,
                    "metadata_preprocessor": str(preprocessor_path) if model_type != "image" else None,
                },
                checkpoint_path,
            )
        else:
            stale_epochs += 1
            if stale_epochs >= patience:
                print(f"Early stopping after epoch {epoch}")
                break

    pd.DataFrame(history).to_csv(log_dir / f"training_history_{model_type}{suffix}.csv", index=False)
    save_json(
        {
            "model_type": model_type,
            "best_validation_macro_f1": best_metric,
            "epochs_completed": len(history),
            "elapsed_seconds": time.time() - started,
            "device": str(device),
            "checkpoint": str(checkpoint_path),
        },
        log_dir / f"training_summary_{model_type}{suffix}.json",
    )
    return checkpoint_path


def load_checkpoint_model(checkpoint_path: str | Path, device: torch.device | None = None):
    target_device = device or get_device()
    checkpoint = torch.load(checkpoint_path, map_location=target_device, weights_only=False)
    model = build_model(
        checkpoint["model_type"],
        len(checkpoint["class_codes"]),
        checkpoint.get("metadata_dim"),
        checkpoint["config"],
    )
    model.load_state_dict(checkpoint["state_dict"])
    model.to(target_device).eval()
    return model, checkpoint
