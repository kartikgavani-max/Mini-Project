from __future__ import annotations

import argparse
from pathlib import Path

from skin_lesion_ai.config import load_config, resolve_project_path
from skin_lesion_ai.evaluation import evaluate_checkpoint, run_missingness_sweep


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate a trained skin-lesion model")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--model", choices=["image", "metadata", "multimodal"], required=True)
    parser.add_argument("--checkpoint")
    parser.add_argument("--missing-probability", type=float, default=0.0)
    parser.add_argument("--missingness-sweep", action="store_true")
    args = parser.parse_args()

    config = load_config(args.config)
    checkpoint = Path(args.checkpoint) if args.checkpoint else resolve_project_path(
        config, config["paths"]["checkpoints_dir"]
    ) / f"best_{args.model}.pt"
    test_csv = resolve_project_path(config, config["paths"]["splits_dir"]) / "test.csv"
    if args.missingness_sweep:
        results = run_missingness_sweep(checkpoint, test_csv, [0.0, 0.1, 0.2, 0.3])
        output = resolve_project_path(config, config["paths"]["predictions_dir"]) / "missingness_sweep.csv"
        results.to_csv(output, index=False)
        print(results.to_string(index=False))
        print(f"Saved sweep results to {output}")
    else:
        metrics = evaluate_checkpoint(
            checkpoint,
            test_csv,
            missing_probability=args.missing_probability,
        )
        print(
            f"accuracy={metrics['accuracy']:.4f} | balanced_accuracy={metrics['balanced_accuracy']:.4f} "
            f"| macro_f1={metrics['macro_f1']:.4f}"
        )


if __name__ == "__main__":
    main()

