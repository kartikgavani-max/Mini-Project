# Image-only Model Report

**Run date:** 2026-12-07  
**Model type:** `image`  
**Device:** CUDA / NVIDIA GeForce RTX 4050 Laptop GPU  
**Test split:** `data/processed/splits/test.csv` (1,493 images; lesion-level frozen split)  
**Checkpoint:** `D:\Multimodal_Skin_Lesion_Project\artifacts\checkpoints\best_image_gpu.pt`

## Held-out test result

| Metric | Result |
|---|---:|
| Accuracy | 0.8078 (80.78%) |
| Balanced accuracy | 0.6536 (65.36%) |
| Macro F1 | 0.6545 (65.45%) |
| Weighted F1 | 0.8019 (80.19%) |
| Test loss | 0.5409 |

## Class-wise results

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| akiec | 0.4483 (44.83%) | 0.7358 (73.58%) | 0.5571 (55.71%) | 53 |
| bcc | 0.7667 (76.67%) | 0.5610 (56.10%) | 0.6479 (64.79%) | 82 |
| bkl | 0.6739 (67.39%) | 0.5962 (59.62%) | 0.6327 (63.27%) | 156 |
| df | 0.5385 (53.85%) | 0.3043 (30.43%) | 0.3889 (38.89%) | 23 |
| mel | 0.6565 (65.65%) | 0.5000 (50.00%) | 0.5677 (56.77%) | 172 |
| nv | 0.8799 (87.99%) | 0.9281 (92.81%) | 0.9034 (90.34%) | 987 |
| vasc | 0.8261 (82.61%) | 0.9500 (95.00%) | 0.8837 (88.37%) | 20 |

## Interpretation

The metrics are measured on the untouched test split and are comparable with the other model reports because all models use the same frozen lesion-level split. This is a research result from one seed, not a clinically validated diagnostic result. Rare-class performance should be interpreted with the reported support counts.

## Reproduction

```powershell
.venv-gpu\Scripts\Activate.ps1
python scripts/evaluate_model.py --config configs/default.yaml --model image --checkpoint artifacts/checkpoints/best_image_gpu.pt
```
