# Review Notes

## Short explanation

Our project studies seven-class skin-lesion classification using dermoscopic images and the limited clinical metadata in HAM10000. Because multimodal fusion has already been studied, we are not claiming that combining images and metadata is entirely new. We are conducting a controlled comparison of image-only, metadata-only and multimodal models on the same lesion-level split. We also investigate class imbalance and controlled missing metadata using macro F1 and class-wise recall.

## Questions and answers

### Why multimodal learning

The lesion image contains visual evidence, while age, recorded sex and anatomical location provide context. The project tests whether that context contributes measurable value.

### Why split by lesion ID

HAM10000 may contain multiple photographs of the same lesion. Placing related photographs in both training and testing would leak lesion-specific information and inflate performance.

### Why not use accuracy alone

The class distribution is highly imbalanced. A model can achieve high accuracy by predicting the dominant class while performing poorly on rare classes.

### What is the contribution

The contribution is a reproducible, leakage-aware comparison and robustness analysis, not a guaranteed accuracy improvement or an entirely novel architecture.

### Is the app a medical diagnostic system

No. It is an educational research prototype without clinical validation.

### Why start with feature concatenation

A transparent baseline is required before deciding whether a more complex fusion method adds value.

## Evidence to show

- verified literature matrix;
- dataset audit summary;
- class-distribution chart;
- permanent split summary;
- architecture diagram;
- validation and test metrics;
- confusion matrices;
- missingness sweep;
- Grad-CAM examples;
- working application;
- limitations and disclaimer.

