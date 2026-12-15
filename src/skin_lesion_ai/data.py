from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
import pandas as pd
import torch
from PIL import Image
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from torch.utils.data import Dataset
from torchvision import transforms

from .constants import CLASS_CODES, REQUIRED_METADATA_COLUMNS


@dataclass(frozen=True)
class DatasetAudit:
    metadata_rows: int
    unique_images: int
    unique_lesions: int
    image_files_found: int
    missing_image_files: int
    orphan_image_files: int
    duplicate_image_ids: int
    class_counts: dict[str, int]
    missing_values: dict[str, int]

    def as_dict(self) -> dict:
        return {
            "metadata_rows": self.metadata_rows,
            "unique_images": self.unique_images,
            "unique_lesions": self.unique_lesions,
            "image_files_found": self.image_files_found,
            "missing_image_files": self.missing_image_files,
            "orphan_image_files": self.orphan_image_files,
            "duplicate_image_ids": self.duplicate_image_ids,
            "class_counts": self.class_counts,
            "missing_values": self.missing_values,
        }


def validate_metadata(frame: pd.DataFrame) -> None:
    missing = sorted(set(REQUIRED_METADATA_COLUMNS) - set(frame.columns))
    if missing:
        raise ValueError(f"Metadata is missing required columns: {missing}")
    unknown = sorted(set(frame["dx"].dropna().astype(str).str.lower()) - set(CLASS_CODES))
    if unknown:
        raise ValueError(f"Metadata contains unexpected diagnosis codes: {unknown}")
    inconsistent = frame.groupby("lesion_id")["dx"].nunique(dropna=False)
    inconsistent = inconsistent[inconsistent > 1]
    if not inconsistent.empty:
        examples = inconsistent.index.astype(str).tolist()[:10]
        raise ValueError(f"Some lesion_id values map to multiple classes: {examples}")


def index_images(raw_dir: str | Path, extensions: Iterable[str]) -> dict[str, Path]:
    root = Path(raw_dir)
    allowed = {extension.lower() for extension in extensions}
    image_index: dict[str, Path] = {}
    duplicate_stems: set[str] = set()
    if not root.exists():
        return image_index
    for path in root.rglob("*"):
        if path.is_file() and path.suffix.lower() in allowed:
            if path.stem in image_index and image_index[path.stem] != path:
                duplicate_stems.add(path.stem)
            image_index[path.stem] = path.resolve()
    if duplicate_stems:
        examples = sorted(duplicate_stems)[:10]
        raise ValueError(f"Duplicate image stems found in raw data: {examples}")
    return image_index


def load_and_audit_metadata(
    metadata_csv: str | Path,
    raw_dir: str | Path,
    extensions: Sequence[str],
) -> tuple[pd.DataFrame, DatasetAudit]:
    metadata_path = Path(metadata_csv)
    if not metadata_path.exists():
        raise FileNotFoundError(
            f"Metadata CSV not found: {metadata_path}. Follow docs/DATASET_GUIDE.md first."
        )
    separator = "\t" if metadata_path.suffix.lower() in {".tab", ".tsv"} else ","
    frame = pd.read_csv(metadata_path, sep=separator)
    validate_metadata(frame)
    frame = frame.copy()
    frame["dx"] = frame["dx"].astype(str).str.lower()
    image_index = index_images(raw_dir, extensions)
    frame["image_path"] = frame["image_id"].map(
        lambda value: str(image_index.get(str(value), ""))
    )
    metadata_ids = set(frame["image_id"].astype(str))
    missing_image_files = int((frame["image_path"] == "").sum())
    orphan_image_files = len(set(image_index) - metadata_ids)
    audit = DatasetAudit(
        metadata_rows=len(frame),
        unique_images=int(frame["image_id"].nunique()),
        unique_lesions=int(frame["lesion_id"].nunique()),
        image_files_found=len(image_index),
        missing_image_files=missing_image_files,
        orphan_image_files=orphan_image_files,
        duplicate_image_ids=int(frame["image_id"].duplicated().sum()),
        class_counts={
            key: int(value)
            for key, value in frame["dx"].value_counts().sort_index().items()
        },
        missing_values={
            column: int(frame[column].isna().sum())
            for column in ("age", "sex", "localization")
        },
    )
    return frame, audit


def create_lesion_level_splits(
    frame: pd.DataFrame,
    train_fraction: float,
    validation_fraction: float,
    test_fraction: float,
    seed: int,
) -> pd.DataFrame:
    fractions = np.array([train_fraction, validation_fraction, test_fraction], dtype=float)
    if not np.isclose(fractions.sum(), 1.0):
        raise ValueError(f"Split fractions must sum to 1.0, received {fractions.sum():.6f}")
    if (fractions <= 0).any():
        raise ValueError("All split fractions must be positive")
    validate_metadata(frame)

    lesion_table = (
        frame.groupby("lesion_id", as_index=False)
        .agg(dx=("dx", "first"), image_count=("image_id", "size"))
        .sort_values("lesion_id")
        .reset_index(drop=True)
    )
    train_lesions, temporary = train_test_split(
        lesion_table,
        train_size=train_fraction,
        random_state=seed,
        stratify=lesion_table["dx"],
    )
    relative_validation = validation_fraction / (validation_fraction + test_fraction)
    validation_lesions, test_lesions = train_test_split(
        temporary,
        train_size=relative_validation,
        random_state=seed + 1,
        stratify=temporary["dx"],
    )
    assignments = pd.concat(
        [
            train_lesions.assign(split="train"),
            validation_lesions.assign(split="validation"),
            test_lesions.assign(split="test"),
        ],
        ignore_index=True,
    )[["lesion_id", "split"]]
    result = frame.merge(assignments, on="lesion_id", how="left", validate="many_to_one")
    if result["split"].isna().any():
        raise RuntimeError("Some records did not receive a split assignment")
    assert_no_group_leakage(result)
    return result


def assert_no_group_leakage(frame: pd.DataFrame) -> None:
    leakage = frame.groupby("lesion_id")["split"].nunique()
    leakage = leakage[leakage > 1]
    if not leakage.empty:
        raise AssertionError(f"Lesion leakage detected for {len(leakage)} lesion_id values")


def build_metadata_preprocessor(
    include_missing_indicators: bool = True,
) -> ColumnTransformer:
    numeric = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(strategy="median", add_indicator=include_missing_indicators),
            ),
            ("scaler", StandardScaler()),
        ]
    )
    categorical = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="constant", fill_value="Unknown")),
            (
                "one_hot",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False, dtype=np.float32),
            ),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("age", numeric, ["age"]),
            ("categorical", categorical, ["sex", "localization"]),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )


def image_transforms(image_size: int, training: bool):
    if training:
        return transforms.Compose(
            [
                transforms.RandomResizedCrop(image_size, scale=(0.80, 1.0)),
                transforms.RandomHorizontalFlip(),
                transforms.RandomVerticalFlip(p=0.2),
                transforms.RandomRotation(20),
                transforms.ColorJitter(brightness=0.12, contrast=0.12, saturation=0.08),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=(0.485, 0.456, 0.406),
                    std=(0.229, 0.224, 0.225),
                ),
            ]
        )
    return transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=(0.485, 0.456, 0.406),
                std=(0.229, 0.224, 0.225),
            ),
        ]
    )


class HAM10000Dataset(Dataset):
    def __init__(
        self,
        frame: pd.DataFrame,
        class_codes: Sequence[str] = CLASS_CODES,
        transform=None,
        metadata_matrix: np.ndarray | None = None,
        metadata_mask_probability: float = 0.0,
        seed: int = 42,
        load_image: bool = True,
    ) -> None:
        self.frame = frame.reset_index(drop=True).copy()
        self.class_codes = tuple(class_codes)
        self.class_to_index = {code: index for index, code in enumerate(self.class_codes)}
        self.transform = transform
        self.metadata_matrix = metadata_matrix
        self.metadata_mask_probability = float(metadata_mask_probability)
        self.seed = int(seed)
        self.load_image = bool(load_image)
        if metadata_matrix is not None and len(metadata_matrix) != len(self.frame):
            raise ValueError("metadata_matrix and frame must contain the same number of rows")

    def __len__(self) -> int:
        return len(self.frame)

    def _load_image(self, path: str) -> torch.Tensor:
        if not path:
            raise FileNotFoundError("Record has no matched image_path")
        with Image.open(path) as image:
            image = image.convert("RGB")
            return self.transform(image) if self.transform else transforms.ToTensor()(image)

    def __getitem__(self, index: int) -> dict[str, torch.Tensor | str]:
        row = self.frame.iloc[index]
        item: dict[str, torch.Tensor | str] = {
            "label": torch.tensor(self.class_to_index[str(row["dx"])], dtype=torch.long),
            "image_id": str(row["image_id"]),
            "lesion_id": str(row["lesion_id"]),
        }
        if self.load_image:
            item["image"] = self._load_image(str(row["image_path"]))
        if self.metadata_matrix is not None:
            metadata = np.asarray(self.metadata_matrix[index], dtype=np.float32).copy()
            if self.metadata_mask_probability > 0:
                rng = np.random.default_rng(self.seed + index)
                mask = rng.random(metadata.shape[0]) < self.metadata_mask_probability
                metadata[mask] = 0.0
            item["metadata"] = torch.from_numpy(metadata)
        return item


def calculate_class_weights(labels: Sequence[int], num_classes: int) -> torch.Tensor:
    counts = np.bincount(np.asarray(labels, dtype=int), minlength=num_classes)
    if (counts == 0).any():
        raise ValueError(f"Cannot calculate class weights with empty classes: {counts.tolist()}")
    weights = len(labels) / (num_classes * counts.astype(np.float64))
    return torch.tensor(weights, dtype=torch.float32)
