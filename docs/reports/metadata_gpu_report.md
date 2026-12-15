# Metadata-only Model Report

**Run date:** 2026-12-07  
**Model type:** `metadata`  
**Device:** CUDA / NVIDIA GeForce RTX 4050 Laptop GPU  
**Test split:** `data/processed/splits/test.csv` (1,493 images; lesion-level frozen split)  
**Checkpoint:** `D:\Multimodal_Skin_Lesion_Project\artifacts\checkpoints\best_metadata_gpu.pt`

## Held-out test result

| Metric | Result |
|---|---:|
| Accuracy | 0.6571 (65.71%) |
| Balanced accuracy | 0.2192 (21.92%) |
| Macro F1 | 0.2037 (20.37%) |
| Weighted F1 | 0.6219 (62.19%) |
| Test loss | 1.3830 |

## Class-wise results

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| akiec | 0.0000 (0.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | 53 |
| bcc | 0.0000 (0.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | 82 |
| bkl | 0.2663 (26.63%) | 0.3397 (33.97%) | 0.2986 (29.86%) | 156 |
| df | 0.0000 (0.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | 23 |
| mel | 0.2624 (26.24%) | 0.3081 (30.81%) | 0.2834 (28.34%) | 172 |
| nv | 0.8057 (80.57%) | 0.8865 (88.65%) | 0.8442 (84.42%) | 987 |
| vasc | 0.0000 (0.00%) | 0.0000 (0.00%) | 0.0000 (0.00%) | 20 |

## Interpretation

The metrics are measured on the untouched test split and are comparable with the other model reports because all models use the same frozen lesion-level split. This is a research result from one seed, not a clinically validated diagnostic result. Rare-class performance should be interpreted with the reported support counts.

## Reproduction

```powershell
.venv-gpu\Scripts\Activate.ps1
python scripts/evaluate_model.py --config configs/default.yaml --model metadata --checkpoint artifacts/checkpoints/best_metadata_gpu.pt
```
