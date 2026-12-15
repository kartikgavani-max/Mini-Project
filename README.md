# Multimodal Skin Lesion Classification

This repository implements the approved mini-project on seven-class skin-lesion classification using HAM10000 dermoscopic images and the available age, sex, and localization metadata.

The main experiment compares:

1. an image-only EfficientNet-B0 model;
2. a metadata-only multilayer perceptron;
3. an image-plus-metadata feature-concatenation model;
4. class-imbalance-aware and missing-metadata-aware variants.

The project is an educational research prototype. It is not clinically validated and must not be used for diagnosis or treatment decisions.

## Current verified state

The official HAM10000 dataset is already installed and audited in this project folder. All 10,015 images match the metadata, and the frozen lesion-grouped split has zero lesion overlap. Image-only, metadata-only, and multimodal GPU baselines are complete, with robustness, imbalance, failure-case, and Grad-CAM evidence documented in `docs/FINAL_REPORT.md`. Multiple-seed replication and full image/multimodal class-weighted runs are recommended extensions. See `docs/CURRENT_STATUS.md` and `data/processed/splits/SPLIT_MANIFEST.md`.

## Repository workflow

The maintained final findings are in `docs/FINAL_REPORT.md`; generated artifacts and source-level handoff notes are in `docs/` and `artifacts/`.

```text
HAM10000 source files
        |
        v
dataset audit -> lesion-level split -> shared data loaders
        |                                  |
        +----------------------+-----------+
                               v
             image / metadata / multimodal models
                               |
                               v
              evaluation, robustness, Grad-CAM
                               |
                               v
                    Streamlit demonstration
```

## Quick start

### 1. Create the environment

```powershell
cd D:\Multimodal_Skin_Lesion_Project
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

If the current Python environment already contains the dependencies, editable installation alone is enough:

```powershell
pip install -e . --no-deps
```

### 2. Obtain HAM10000 (already completed in this copy)

Follow `docs/DATASET_GUIDE.md`. Place the metadata and image files below `data/raw/ham10000`.

### 3. Audit and split

```powershell
python scripts/audit_dataset.py --config configs/default.yaml
python scripts/create_splits.py --config configs/default.yaml
```

### 4. Train baselines

```powershell
python scripts/train_model.py --config configs/default.yaml --model image
python scripts/train_model.py --config configs/default.yaml --model metadata
python scripts/train_model.py --config configs/default.yaml --model multimodal
```

### 5. Evaluate and run the application

```powershell
python scripts/evaluate_model.py --config configs/default.yaml --model multimodal
streamlit run app/streamlit_app.py
```

## Important evaluation rules

- Split by `lesion_id`, never by `image_id`.
- Fit metadata preprocessing only on the training split.
- Apply image augmentation only to training data.
- Use the same saved split files for every model.
- Treat macro F1 as the primary selection metric.
- Keep naturally missing values separate from controlled simulated missingness.
- Do not report published results as results achieved by this project.

See `docs/EXPERIMENT_PROTOCOL.md` for the complete protocol.
