from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from skin_lesion_ai.config import ensure_output_directories, load_config, resolve_project_path
from skin_lesion_ai.data import load_and_audit_metadata
from skin_lesion_ai.utils import save_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit HAM10000 metadata and image files")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--allow-missing-images", action="store_true")
    args = parser.parse_args()

    config = load_config(args.config)
    ensure_output_directories(config)
    metadata_path = resolve_project_path(config, config["paths"]["metadata_csv"])
    raw_dir = resolve_project_path(config, config["paths"]["raw_dir"])
    processed_dir = resolve_project_path(config, config["paths"]["processed_dir"])

    frame, audit = load_and_audit_metadata(
        metadata_path,
        raw_dir,
        config["data"]["image_extensions"],
    )
    save_json(audit.as_dict(), processed_dir / "dataset_audit.json")
    frame.to_csv(processed_dir / "metadata_indexed.csv", index=False)

    class_table = pd.Series(audit.class_counts, name="records").rename_axis("class")
    print("\nClass distribution\n", class_table.to_string())
    print("\nMissing values\n", pd.Series(audit.missing_values).to_string())
    print("\nAudit summary")
    for key, value in audit.as_dict().items():
        if not isinstance(value, dict):
            print(f"  {key}: {value}")

    if audit.missing_image_files and not args.allow_missing_images:
        raise SystemExit(
            f"Audit failed: {audit.missing_image_files} metadata rows have no image file. "
            "Use --allow-missing-images only for investigation, not training."
        )
    print(f"\nSaved audit outputs to {processed_dir}")


if __name__ == "__main__":
    main()

