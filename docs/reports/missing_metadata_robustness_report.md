# Controlled Missing-Metadata Robustness Report

**Run date:** 2026-12-09  
**Dataset:** HAM10000, frozen lesion-level test split (1,493 images)  
**Checkpoints:** `best_metadata_gpu.pt` and `best_multimodal_gpu.pt`  
**Protocol:** independently mask each metadata field (`age`, `sex`, `localization`) with probability *p* at evaluation time.

## Results

| Model | Missing probability | Accuracy | Balanced accuracy | Macro F1 | Weighted F1 |
|---|---:|---:|---:|---:|---:|
| Metadata-only | 0.00 | 0.6571 | 0.2192 | 0.2037 | 0.6219 |
| Metadata-only | 0.10 | 0.6437 | 0.2108 | 0.1957 | 0.6087 |
| Metadata-only | 0.20 | 0.6256 | 0.2013 | 0.1862 | 0.5919 |
| Metadata-only | 0.30 | 0.6102 | 0.1900 | 0.1758 | 0.5774 |
| Multimodal | 0.00 | 0.8111 | 0.6234 | 0.6277 | 0.7988 |
| Multimodal | 0.10 | 0.7937 | 0.5998 | 0.6161 | 0.7768 |
| Multimodal | 0.20 | 0.7843 | 0.5714 | 0.6027 | 0.7618 |
| Multimodal | 0.30 | 0.7790 | 0.5535 | 0.5939 | 0.7516 |

## Interpretation

Performance decreases monotonically as metadata becomes less reliable for both models. At 30% masking, multimodal macro F1 decreases by 0.0338 from its unmasked value, while metadata-only macro F1 decreases by 0.0279. The multimodal model remains substantially stronger than metadata-only at every tested missingness level because image evidence remains available.

These are controlled robustness results, not evidence that missing clinical fields are missing at random in real deployment. The experiment uses one trained checkpoint per model and one evaluation seed.

## Artifacts

- Combined table: `artifacts/predictions/missingness_sweep_by_model.csv`
- Per-level metrics: `artifacts/predictions/metrics_missingness_*.json` and `metrics_multimodal_missingness_*.json`
