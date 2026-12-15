from __future__ import annotations

import json
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
METRICS_DIR = ROOT / "artifacts" / "predictions"
REPORT_DIR = ROOT / "docs" / "reports"
MODELS = ("metadata", "image", "multimodal")


def load_metrics(model: str) -> dict:
    path = METRICS_DIR / f"metrics_{model}_missing_0.00.json"
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def pct(value: float) -> str:
    return f"{value:.4f} ({value * 100:.2f}%)"


def report(model: str, metrics: dict) -> str:
    report_name = {"metadata": "Metadata-only", "image": "Image-only", "multimodal": "Multimodal"}[model]
    rows = []
    for code, values in metrics["classification_report"].items():
        if code in {"accuracy", "macro avg", "weighted avg"}:
            continue
        rows.append(
            f"| {code} | {pct(values['precision'])} | {pct(values['recall'])} | {pct(values['f1-score'])} | {int(values['support'])} |"
        )
    return f"""# {report_name} Model Report

**Run date:** {date.today().isoformat()}  
**Model type:** `{model}`  
**Device:** CUDA / NVIDIA GeForce RTX 4050 Laptop GPU  
**Test split:** `data/processed/splits/test.csv` (1,493 images; lesion-level frozen split)  
**Checkpoint:** `{metrics['checkpoint']}`

## Held-out test result

| Metric | Result |
|---|---:|
| Accuracy | {pct(metrics['accuracy'])} |
| Balanced accuracy | {pct(metrics['balanced_accuracy'])} |
| Macro F1 | {pct(metrics['macro_f1'])} |
| Weighted F1 | {pct(metrics['weighted_f1'])} |
| Test loss | {metrics['loss']:.4f} |

## Class-wise results

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
{chr(10).join(rows)}

## Interpretation

The metrics are measured on the untouched test split and are comparable with the other model reports because all models use the same frozen lesion-level split. This is a research result from one seed, not a clinically validated diagnostic result. Rare-class performance should be interpreted with the reported support counts.

## Reproduction

```powershell
.venv-gpu\\Scripts\\Activate.ps1
python scripts/evaluate_model.py --config configs/default.yaml --model {model} --checkpoint artifacts/checkpoints/best_{model}_gpu.pt
```
"""


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    all_metrics = {model: load_metrics(model) for model in MODELS}
    for model, metrics in all_metrics.items():
        (REPORT_DIR / f"{model}_gpu_report.md").write_text(report(model, metrics), encoding="utf-8")

    comparison_rows = []
    for model, metrics in all_metrics.items():
        comparison_rows.append(
            f"| {model} | {pct(metrics['accuracy'])} | {pct(metrics['balanced_accuracy'])} | {pct(metrics['macro_f1'])} | {pct(metrics['weighted_f1'])} |"
        )
    ranked = sorted(MODELS, key=lambda model: all_metrics[model]["macro_f1"], reverse=True)
    comparison = f"""# GPU Model Comparison Report

**Run date:** {date.today().isoformat()}  
**Hardware:** NVIDIA GeForce RTX 4050 Laptop GPU, CUDA 12.8  
**Dataset:** HAM10000, 10,015 images, 7 classes  
**Evaluation:** identical frozen lesion-level test split with 1,493 images and 1,121 lesions  
**Primary metric:** macro F1

## Comparison

| Model | Accuracy | Balanced accuracy | Macro F1 | Weighted F1 |
|---|---:|---:|---:|---:|
{chr(10).join(comparison_rows)}

## Ranking by macro F1

1. **{ranked[0]}** - {all_metrics[ranked[0]]['macro_f1']:.4f}
2. **{ranked[1]}** - {all_metrics[ranked[1]]['macro_f1']:.4f}
3. **{ranked[2]}** - {all_metrics[ranked[2]]['macro_f1']:.4f}

The image-only model is the strongest of these single-seed runs by macro F1. The multimodal model is slightly higher in accuracy than the image-only model but lower in balanced accuracy and macro F1, so the current evidence does not support claiming that metadata fusion improves the primary metric.

## Experiment artifacts

- [Metadata-only report](metadata_gpu_report.md)
- [Image-only report](image_gpu_report.md)
- [Multimodal report](multimodal_gpu_report.md)
- [Metadata test metrics](../../artifacts/predictions/metrics_metadata_missing_0.00.json)
- [Image test metrics](../../artifacts/predictions/metrics_image_missing_0.00.json)
- [Multimodal test metrics](../../artifacts/predictions/metrics_multimodal_missing_0.00.json)

## Limitations

- Results use one random seed (`42`) and one training configuration per model.
- The models are not clinically validated and must not be used for diagnosis.
- Multiple-seed, class-weighting, missing-metadata, calibration, and failure-case analyses remain separate follow-up experiments.
"""
    (REPORT_DIR / "gpu_model_comparison_report.md").write_text(comparison, encoding="utf-8")


if __name__ == "__main__":
    main()
