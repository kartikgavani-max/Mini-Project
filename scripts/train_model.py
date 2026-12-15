from __future__ import annotations

import argparse

from skin_lesion_ai.config import ensure_output_directories, load_config
from skin_lesion_ai.training import train_model


def main() -> None:
    parser = argparse.ArgumentParser(description="Train a skin-lesion model")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--model", choices=["image", "metadata", "multimodal"], required=True)
    parser.add_argument("--epochs", type=int)
    parser.add_argument("--batch-size", type=int)
    parser.add_argument("--pretrained", choices=["true", "false"])
    parser.add_argument("--class-weighting", choices=["none", "balanced"])
    parser.add_argument("--loss", choices=["cross_entropy", "focal"])
    parser.add_argument("--seed", type=int)
    parser.add_argument("--run-tag", default="")
    parser.add_argument("--amp", action="store_true", help="Use CUDA mixed-precision training")
    args = parser.parse_args()

    config = load_config(args.config)
    if args.epochs is not None:
        config["training"]["epochs"] = args.epochs
    if args.batch_size is not None:
        config["training"]["batch_size"] = args.batch_size
    if args.pretrained is not None:
        config["model"]["pretrained"] = args.pretrained == "true"
    if args.class_weighting is not None:
        config["training"]["class_weighting"] = args.class_weighting
    if args.loss is not None:
        config["training"]["loss"] = args.loss
    if args.seed is not None:
        config["project"]["seed"] = args.seed
    if args.run_tag:
        config["project"]["run_tag"] = args.run_tag
    if args.amp:
        config["training"]["amp"] = True
    ensure_output_directories(config)
    checkpoint = train_model(config, args.model)
    print(f"Saved best checkpoint to {checkpoint}")


if __name__ == "__main__":
    main()
