# Class-Imbalance Experiment: Metadata-only Model

**Run date:** 2026-12-09  
**Dataset:** HAM10000, frozen lesion-level test split (1,493 images)  
**Training change:** inverse-frequency balanced cross-entropy class weights  
**Checkpoint:** `artifacts/checkpoints/best_metadata_balanced_gpu.pt`

| Model | Accuracy | Balanced accuracy | Macro F1 |
|---|---:|---:|---:|
| Unweighted metadata baseline | 0.6571 | 0.2192 | 0.2037 |
| Balanced metadata | 0.4186 | 0.3063 | 0.2144 |

Balanced weighting substantially improves balanced accuracy (+0.0871) and slightly improves macro F1 (+0.0107), while reducing overall accuracy because the model gives more weight to rare classes. This is a single-seed experiment and should not be treated as a final model-selection result.

The corresponding image-weighted run was attempted with CUDA but exceeded the available execution window at batch size 2 without producing a checkpoint; no image result is reported.
