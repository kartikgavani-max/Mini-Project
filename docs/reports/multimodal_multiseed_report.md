# Multimodal Multiple-Seed Report

**Run date:** 2026-12-09  
**Dataset:** HAM10000, same frozen lesion-level test split (1,493 images)

| Seed | Accuracy | Balanced accuracy | Macro F1 | Weighted F1 |
|---:|---:|---:|---:|---:|
| 42 | 0.8111 | 0.6234 | 0.6277 | 0.7988 |
| 7 | 0.8265 | 0.6858 | 0.7108 | 0.8131 |

The seed-7 run completed all 25 configured epochs after fixing a training-loader edge case: incomplete training batches are now dropped so the metadata encoder's BatchNorm never receives a one-sample batch. Validation and test examples remain fully included. The two seeds show meaningful variation, so the primary comparison should continue to be reported as seed 42 with this replication as supporting evidence rather than as a pooled estimate.

Artifacts: `artifacts/checkpoints/best_multimodal_seed7_gpu.pt` and `artifacts/predictions/metrics_multimodal_seed7_missing_0.00.json`.
