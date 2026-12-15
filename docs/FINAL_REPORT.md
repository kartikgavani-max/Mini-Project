# Multimodal Skin Lesion Classification — Final Project Report

## Scope and safety

This project compares image-only, metadata-only, and image-plus-metadata models for seven-class HAM10000 skin-lesion classification. It is an educational research prototype, not a clinical diagnostic system. Predictions must not be used for diagnosis or treatment decisions.

## Reproducible dataset protocol

- 10,015 HAM10000 images and metadata rows were audited.
- The data contain 7,470 lesion groups, with no missing, orphan, or duplicate image records.
- The permanent split is lesion-grouped: 70% train, 15% validation, 15% test.
- The untouched test split contains 1,493 images and 1,121 lesions.
- All models use the same frozen split and seed 42 for the primary comparison.

## Primary held-out comparison

| Model | Accuracy | Balanced accuracy | Macro F1 | Weighted F1 |
|---|---:|---:|---:|---:|
| Metadata-only | 0.6571 | 0.2192 | 0.2037 | 0.6219 |
| Image-only | 0.8078 | 0.6536 | **0.6545** | 0.8019 |
| Multimodal | **0.8111** | 0.6234 | 0.6277 | 0.7988 |

The image-only model is the strongest by the primary metric in the seed-42 comparison, macro F1. The multimodal model has marginally higher accuracy but lower balanced accuracy and macro F1 in that primary run, so this project does not claim that metadata fusion improves performance. A completed seed-7 multimodal replication scored macro F1 0.7108; this supports replication value but does not replace the prespecified seed-42 comparison.

## Robustness and imbalance

Controlled masking of age, sex, and localization reduced multimodal macro F1 from 0.6277 at 0% masking to 0.5939 at 30% masking. The metadata-only model decreased from 0.2037 to 0.1758. The multimodal model remained stronger because image evidence was still available. Full results are in `reports/missing_metadata_robustness_report.md`.

The balanced metadata experiment improved balanced accuracy from 0.2192 to 0.3063 and macro F1 from 0.2037 to 0.2144, while reducing accuracy to 0.4186. Image and multimodal balanced-weight runs were not included because the image training job exceeded the available execution window; no unsupported result is reported. A three-seed metadata-only replication (seeds 42, 7 and 123) produced macro F1 mean ± SD of 0.1821 ± 0.0152; full results are in `reports/metadata_multiseed_report.md`.

## Error analysis and explainability

For the image-only model, the most frequent held-out confusion was melanoma predicted as nevus (63 cases), followed by seborrheic keratosis predicted as nevus (32 cases). This is consistent with the dominant nevus class and illustrates why accuracy alone is insufficient. High-confidence errors included:

- `ISIC_0034087`: melanoma predicted as nevus, confidence 0.9996.
- `ISIC_0028760`: melanoma predicted as nevus, confidence 0.9977.

Grad-CAM overlays for three correct predictions and three representative errors are in `artifacts/figures/real_gradcam/`, with a manifest at `examples.csv`. The overlays show influential image regions, not causal explanations or evidence of clinical correctness. Full qualitative review is in `reports/gradcam_failure_case_review.md`.

## Application and verification

The Streamlit demonstration supports image, metadata, multimodal prediction, probability display, Grad-CAM overlays, and a research-only disclaimer. The automated test suite passes all 5 tests. The previously recorded Streamlit health check returned HTTP 200.

## Limitations and conclusion

The study uses one dataset, one primary seed for the core comparison, and no external validation. HAM10000 population and acquisition bias, rare-class support, missing-data assumptions, calibration, and clinical applicability remain limitations. Metadata-only multi-seed replication and a completed multimodal seed-7 replication are available; a fully scheduled image-only multi-seed replication and full image/multimodal class-weighted runs remain recommended extensions, not silently substituted with incomplete results.

Within the completed protocol, image-only classification achieved the best macro F1, while multimodal fusion achieved the best raw accuracy. The project therefore supports a reproducible comparison and a cautious conclusion: adding the available metadata did not improve the selected primary metric in this experiment.

## Reproduction commands

```powershell
python scripts/audit_dataset.py --config configs/default.yaml
python scripts/create_splits.py --config configs/default.yaml
python scripts/train_model.py --config configs/default.yaml --model image
python scripts/train_model.py --config configs/default.yaml --model metadata
python scripts/train_model.py --config configs/default.yaml --model multimodal
python scripts/evaluate_model.py --config configs/default.yaml --model multimodal
streamlit run app/streamlit_app.py
```
