# Metadata-only Multiple-Seed Report

**Run date:** 2026-12-09  
**Dataset:** HAM10000, same frozen lesion-level test split  
**Model:** metadata-only MLP, unweighted cross-entropy

| Seed | Accuracy | Balanced accuracy | Macro F1 | Weighted F1 |
|---:|---:|---:|---:|---:|
| 42 | 0.6571 | 0.2192 | 0.2037 | 0.6219 |
| 7 | 0.6397 | 0.2111 | 0.1720 | 0.5910 |
| 123 | 0.6758 | 0.1912 | 0.1704 | 0.5933 |
| Mean ± SD | 0.6575 ± 0.0181 | 0.2072 ± 0.0144 | 0.1821 ± 0.0152 | 0.6021 ± 0.0171 |

The metadata-only model is stable in accuracy but shows noticeable variation in macro F1 and balanced accuracy across seeds. This reinforces using macro F1 and class-wise metrics rather than accuracy alone. These results are descriptive; three seeds are not enough for a definitive uncertainty estimate.

## Artifacts

- Metrics table: `artifacts/predictions/metadata_multiseed.csv`
- Checkpoints: `artifacts/checkpoints/best_metadata_gpu.pt`, `best_metadata_seed7_gpu.pt`, and `best_metadata_seed123_gpu.pt`
