# Multimodal Model Report

**Run date:** 2026-12-07  
**Model type:** `multimodal`  
**Device:** CUDA / NVIDIA GeForce RTX 4050 Laptop GPU  
**Test split:** `data/processed/splits/test.csv` (1,493 images; lesion-level frozen split)  
**Checkpoint:** `D:\Multimodal_Skin_Lesion_Project\artifacts\checkpoints\best_multimodal_gpu.pt`

## Held-out test result

| Metric | Result |
|---|---:|
| Accuracy | 0.8111 (81.11%) |
| Balanced accuracy | 0.6234 (62.34%) |
| Macro F1 | 0.6277 (62.77%) |
| Weighted F1 | 0.7988 (79.88%) |
| Test loss | 0.5564 |

## Class-wise results

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| akiec | 0.5211 (52.11%) | 0.6981 (69.81%) | 0.5968 (59.68%) | 53 |
| bcc | 0.7590 (75.90%) | 0.7683 (76.83%) | 0.7636 (76.36%) | 82 |
| bkl | 0.8507 (85.07%) | 0.3654 (36.54%) | 0.5112 (51.12%) | 156 |
| df | 0.7500 (75.00%) | 0.1304 (13.04%) | 0.2222 (22.22%) | 23 |
| mel | 0.5556 (55.56%) | 0.6105 (61.05%) | 0.5817 (58.17%) | 172 |
| nv | 0.8789 (87.89%) | 0.9412 (94.12%) | 0.9090 (90.90%) | 987 |
| vasc | 0.7727 (77.27%) | 0.8500 (85.00%) | 0.8095 (80.95%) | 20 |

## Interpretation

The metrics are measured on the untouched test split and are comparable with the other model reports because all models use the same frozen lesion-level split. This is a research result from one seed, not a clinically validated diagnostic result. Rare-class performance should be interpreted with the reported support counts.

## Reproduction

```powershell
.venv-gpu\Scripts\Activate.ps1
python scripts/evaluate_model.py --config configs/default.yaml --model multimodal --checkpoint artifacts/checkpoints/best_multimodal_gpu.pt
```
