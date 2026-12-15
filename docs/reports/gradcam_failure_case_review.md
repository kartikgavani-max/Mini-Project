# Grad-CAM and Failure-Case Review

**Run date:** 2026-12-09  
**Model:** image-only GPU checkpoint `best_image_gpu.pt`  
**Split:** frozen HAM10000 test split

Six real held-out examples were reviewed: three correct predictions and three failures, selected across multiple true classes. Grad-CAM overlays were generated from the final convolutional feature block.

| Group | Image | True class | Predicted class |
|---|---|---|---|
| Correct | `ISIC_0025837` | bkl | bkl |
| Correct | `ISIC_0032468` | df | df |
| Correct | `ISIC_0029081` | mel | mel |
| Failure | `ISIC_0029836` | bkl | nv |
| Failure | `ISIC_0027613` | df | mel |
| Failure | `ISIC_0029028` | mel | nv |

The sampled errors are plausible visual confusions among overlapping dermoscopic appearances, especially bkl/nv and df/mel. This small qualitative sample is not sufficient to establish explanation faithfulness or clinical usefulness. Grad-CAM highlights model-sensitive image regions, not a diagnosis rationale.

## Artifacts

- Overlay images and index: `artifacts/figures/real_gradcam/`
- Example index: `artifacts/figures/real_gradcam/examples.csv`
