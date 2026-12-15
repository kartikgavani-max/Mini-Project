# Experiment Protocol

## Research question

Compared with an image-only model, does adding available clinical metadata improve lesion-level seven-class classification on HAM10000, and how robust is the multimodal model under class imbalance and missing metadata?

## Fixed experimental controls

- One permanent lesion-level train, validation and test split.
- Identical class ordering across all models.
- Identical held-out test set across all comparisons.
- Training-only fitting of metadata imputation, scaling and categorical encoding.
- Training-only image augmentation.
- Validation macro F1 for checkpoint selection and early stopping.
- Test data used only after model and hyperparameter decisions are fixed.

## Core experiments

| ID | Experiment | Purpose |
| --- | --- | --- |
| E1 | Image-only EfficientNet-B0 | Main visual baseline |
| E2 | Metadata-only multilayer perceptron | Measure metadata information alone |
| E3 | Image plus metadata concatenation | Test the multimodal hypothesis |
| E4 | Standard vs balanced cross-entropy vs optional focal loss | Study class imbalance |
| E5 | 0%, 10%, 20%, and 30% controlled missing metadata | Study robustness to unavailable metadata |
| E6 | Grad-CAM on correct and incorrect predictions | Examine model influence regions |

## Training sequence

1. Train E1 using ordinary cross-entropy.
2. Train E2 using the same split.
3. Train E3 using ordinary cross-entropy.
4. Repeat E3 with balanced class weights.
5. If justified by validation results, repeat with focal loss.
6. Select the imbalance method using validation macro F1 and per-class recall.
7. Evaluate the selected multimodal model under controlled missingness.
8. Produce Grad-CAM examples for representative correct and incorrect cases.

## Metrics

Primary metric:

- macro F1.

Required secondary metrics:

- balanced accuracy;
- overall accuracy;
- weighted F1;
- per-class precision, recall and F1;
- confusion matrix.

Overall accuracy must not be interpreted alone because the dataset is imbalanced.

## Class imbalance commands

Baseline:

```powershell
python scripts/train_model.py --model multimodal --class-weighting none --loss cross_entropy
```

Balanced cross-entropy:

```powershell
python scripts/train_model.py --model multimodal --class-weighting balanced --loss cross_entropy
```

Optional focal-loss comparison:

```powershell
python scripts/train_model.py --model multimodal --class-weighting balanced --loss focal
```

Use separate configuration files or preserve each checkpoint before starting another run. Do not overwrite the only copy of a completed experiment.

## Controlled missingness

```powershell
python scripts/evaluate_model.py --model multimodal --missingness-sweep
```

The sweep sets raw age, sex and localization values to missing at controlled probabilities before applying the fitted training preprocessor. These are artificial robustness tests and must not be described as the natural HAM10000 missingness rate.

## Reproducibility record

For every reported run, record:

- experiment ID and date;
- Git commit or source snapshot;
- configuration file;
- random seed;
- Python, PyTorch and torchvision versions;
- device and training duration;
- best epoch and validation metric;
- checkpoint path;
- test metrics and prediction file;
- deviations from this protocol.

## Interpretation rules

- A multimodal model is better only if the measured comparison supports the claim.
- A small overall gain does not compensate automatically for worse melanoma or minority-class recall.
- Grad-CAM identifies influential image regions, not medically correct reasoning.
- No model result establishes clinical validity.

