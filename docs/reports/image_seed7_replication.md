# Image-only Seed-7 Replication

The image-only model was retrained with seed 7 using the same frozen split and configuration, with batch size reduced to 4 for GPU stability. The long-running process became stalled after producing its best checkpoint at epoch 11 and was stopped; the checkpoint was then evaluated on the untouched test split.

| Seed | Training status | Accuracy | Balanced accuracy | Macro F1 |
|---:|---|---:|---:|---:|
| 42 | Complete primary run | 0.8078 | 0.6536 | 0.6545 |
| 7 | Best checkpoint through epoch 11; late training interrupted | 0.7971 | 0.6425 | 0.6245 |

The seed-7 result is useful as an exploratory replication, but it is not treated as a fully completed multi-seed estimate because the configured training run did not finish its early-stopping schedule.

Artifacts: `artifacts/checkpoints/best_image_seed7_gpu.pt` and the evaluation output `artifacts/predictions/metrics_image_missing_0.00.json`.
