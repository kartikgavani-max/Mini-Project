# GPU Model Comparison Report

**Run date:** 2026-12-07  
**Hardware:** NVIDIA GeForce RTX 4050 Laptop GPU, CUDA 12.8  
**Dataset:** HAM10000, 10,015 images, 7 classes  
**Evaluation:** identical frozen lesion-level test split with 1,493 images and 1,121 lesions  
**Primary metric:** macro F1

## Comparison

| Model | Accuracy | Balanced accuracy | Macro F1 | Weighted F1 |
|---|---:|---:|---:|---:|
| metadata | 0.6571 (65.71%) | 0.2192 (21.92%) | 0.2037 (20.37%) | 0.6219 (62.19%) |
| image | 0.8078 (80.78%) | 0.6536 (65.36%) | 0.6545 (65.45%) | 0.8019 (80.19%) |
| multimodal | 0.8111 (81.11%) | 0.6234 (62.34%) | 0.6277 (62.77%) | 0.7988 (79.88%) |

## Ranking by macro F1

1. **image** - 0.6545
2. **multimodal** - 0.6277
3. **metadata** - 0.2037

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
