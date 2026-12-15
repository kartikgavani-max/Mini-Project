from __future__ import annotations

import argparse

import pandas as pd

from skin_lesion_ai.config import ensure_output_directories, load_config, resolve_project_path
from skin_lesion_ai.data import assert_no_group_leakage, create_lesion_level_splits
from skin_lesion_ai.utils import save_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Create persistent lesion-level data splits")
    parser.add_argument("--config", default="configs/default.yaml")
    args = parser.parse_args()

    config = load_config(args.config)
    ensure_output_directories(config)
    processed_dir = resolve_project_path(config, config["paths"]["processed_dir"])
    splits_dir = resolve_project_path(config, config["paths"]["splits_dir"])
    indexed_csv = processed_dir / "metadata_indexed.csv"
    if not indexed_csv.exists():
        raise FileNotFoundError("Run scripts/audit_dataset.py before creating splits")

    frame = pd.read_csv(indexed_csv)
    if (frame["image_path"].fillna("") == "").any():
        raise ValueError("Cannot create training splits while image files are missing")
    split_config = config["data"]["split"]
    assigned = create_lesion_level_splits(
        frame,
        train_fraction=float(split_config["train"]),
        validation_fraction=float(split_config["validation"]),
        test_fraction=float(split_config["test"]),
        seed=int(config["project"]["seed"]),
    )
    assert_no_group_leakage(assigned)
    splits_dir.mkdir(parents=True, exist_ok=True)
    for split in ("train", "validation", "test"):
        assigned.loc[assigned["split"] == split].to_csv(
            splits_dir / f"{split}.csv", index=False
        )
    assigned.to_csv(splits_dir / "all_splits.csv", index=False)

    summary = {
        split: {
            "records": int(len(part)),
            "unique_lesions": int(part["lesion_id"].nunique()),
            "class_counts": {
                key: int(value)
                for key, value in part["dx"].value_counts().sort_index().items()
            },
        }
        for split, part in assigned.groupby("split")
    }
    save_json(summary, splits_dir / "split_summary.json")
    print(pd.crosstab(assigned["dx"], assigned["split"], margins=True))
    print(f"\nSaved leakage-safe split files to {splits_dir}")


if __name__ == "__main__":
    main()

