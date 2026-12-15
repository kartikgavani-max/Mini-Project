from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

from skin_lesion_ai.constants import CLASS_CODES


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a tiny synthetic dataset for smoke testing")
    parser.add_argument("--output", default="data/raw/synthetic_ham10000")
    parser.add_argument("--lesions-per-class", type=int, default=10)
    parser.add_argument("--image-size", type=int, default=96)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    output = Path(args.output).resolve()
    images_dir = output / "images"
    images_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)
    rows = []
    locations = ["back", "lower extremity", "trunk", "face"]
    sexes = ["male", "female"]
    for class_index, code in enumerate(CLASS_CODES):
        base_color = np.array(
            [50 + class_index * 20, 35 + class_index * 15, 25 + class_index * 10]
        ).clip(0, 255)
        for lesion_index in range(args.lesions_per_class):
            lesion_id = f"SYN_{code}_{lesion_index:03d}"
            repeat_count = 2 if lesion_index % 4 == 0 else 1
            for repeat in range(repeat_count):
                image_id = f"{lesion_id}_{repeat}"
                background = np.full((args.image_size, args.image_size, 3), 205, dtype=np.uint8)
                noise = rng.normal(0, 8, background.shape).astype(np.int16)
                background = np.clip(background.astype(np.int16) + noise, 0, 255).astype(np.uint8)
                image = Image.fromarray(background, mode="RGB")
                draw = ImageDraw.Draw(image)
                radius = 12 + class_index * 2 + int(rng.integers(0, 5))
                cx = args.image_size // 2 + int(rng.integers(-6, 7))
                cy = args.image_size // 2 + int(rng.integers(-6, 7))
                color = tuple(int(value) for value in np.clip(base_color + rng.integers(-10, 11, 3), 0, 255))
                draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=color)
                image.save(images_dir / f"{image_id}.jpg", quality=92)
                rows.append(
                    {
                        "lesion_id": lesion_id,
                        "image_id": image_id,
                        "dx": code,
                        "dx_type": "synthetic",
                        "age": np.nan if lesion_index == 0 else int(rng.integers(20, 85)),
                        "sex": sexes[lesion_index % len(sexes)],
                        "localization": locations[lesion_index % len(locations)],
                        "dataset": "synthetic",
                    }
                )
    metadata = pd.DataFrame(rows)
    metadata.to_csv(output / "HAM10000_metadata.csv", index=False)
    print(f"Created {len(metadata)} synthetic image records in {output}")


if __name__ == "__main__":
    main()

