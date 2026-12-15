from __future__ import annotations

import numpy as np
import pandas as pd

from skin_lesion_ai.constants import CLASS_CODES
from skin_lesion_ai.data import (
    assert_no_group_leakage,
    build_metadata_preprocessor,
    create_lesion_level_splits,
)


def sample_frame(lesions_per_class: int = 12) -> pd.DataFrame:
    rows = []
    for code in CLASS_CODES:
        for index in range(lesions_per_class):
            lesion_id = f"{code}_{index}"
            for repeat in range(2 if index % 5 == 0 else 1):
                rows.append(
                    {
                        "lesion_id": lesion_id,
                        "image_id": f"{lesion_id}_{repeat}",
                        "dx": code,
                        "age": np.nan if index == 0 else 20 + index,
                        "sex": "male" if index % 2 else "female",
                        "localization": "back" if index % 2 else "trunk",
                        "image_path": f"/fake/{lesion_id}_{repeat}.jpg",
                    }
                )
    return pd.DataFrame(rows)


def test_lesion_split_has_no_leakage() -> None:
    split = create_lesion_level_splits(sample_frame(), 0.70, 0.15, 0.15, seed=42)
    assert_no_group_leakage(split)
    assert set(split["split"]) == {"train", "validation", "test"}
    for code in CLASS_CODES:
        assert set(split.loc[split["dx"] == code, "split"]) == {
            "train",
            "validation",
            "test",
        }


def test_metadata_preprocessor_fits_missing_values() -> None:
    frame = sample_frame()[["age", "sex", "localization"]]
    processor = build_metadata_preprocessor(include_missing_indicators=True)
    matrix = processor.fit_transform(frame)
    assert matrix.shape[0] == len(frame)
    assert matrix.shape[1] > 3
    assert np.isfinite(matrix).all()

