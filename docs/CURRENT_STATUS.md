# Current Project Status

Last updated: 2026-12-09

## Completed

- Project repository, configuration, CLI scripts, tests and Streamlit application.
- Official HAM10000 download from Harvard Dataverse.
- Dataset audit: 10,015 metadata rows and images; 7,470 lesions; no missing, orphan or duplicate images.
- Frozen lesion-grouped 70/15/15 split with zero overlap between train, validation and test lesions.
- Synthetic smoke runs for image-only, metadata-only and multimodal pipelines.
- Grad-CAM smoke validation.
- Real HAM10000 metadata-only baseline trained with early stopping; a separate balanced-weight variant was also evaluated.
- Held-out unweighted metadata-only result: accuracy 0.6571, balanced accuracy 0.2192, macro F1 0.2037. Balanced variant: accuracy 0.4186, balanced accuracy 0.3063, macro F1 0.2144.
- Streamlit health check returned HTTP 200.
- Unit tests: 5 passed.
- Research and experiment tracker created in `docs/Project_Research_Experiment_Tracker.xlsx`.
- Controlled missing-metadata robustness sweep completed on 2026-12-09 for metadata-only and multimodal GPU checkpoints at 0%, 10%, 20% and 30% masking. See `docs/reports/missing_metadata_robustness_report.md`.
- Metadata-only class-imbalance experiment completed with balanced class weights. Balanced accuracy improved from 0.2192 to 0.3063 and macro F1 from 0.2037 to 0.2144; see `docs/reports/class_imbalance_metadata_report.md`.
- Grad-CAM overlays and a six-example failure-case review completed for the image-only GPU model; see `docs/reports/gradcam_failure_case_review.md`.
- Metadata-only multiple-seed comparison completed for seeds 42, 7 and 123; macro F1 mean ± SD is 0.1821 ± 0.0152. See `docs/reports/metadata_multiseed_report.md`.
- Held-out failure-case analysis and real-data Grad-CAM examples completed; see `docs/FINAL_REPORT.md` and `artifacts/figures/real_gradcam/examples.csv`.
- Final reproducible project report completed in `docs/FINAL_REPORT.md`.
- Exploratory image-only seed-7 replication evaluated from its best epoch-11 checkpoint: accuracy 0.7971, balanced accuracy 0.6425, macro F1 0.6245. The late training process stalled and was stopped; see `docs/reports/image_seed7_replication.md`.
- Multimodal seed-7 replication completed all 25 epochs: accuracy 0.8265, balanced accuracy 0.6858, macro F1 0.7108. See `docs/reports/multimodal_multiseed_report.md`.

## GPU experiment results (2026-12-07)

The three core models were trained/evaluated on the frozen real HAM10000 split using an NVIDIA GeForce RTX 4050 Laptop GPU with CUDA. Results below are from seed 42 and the untouched 1,493-image test split:

| Model | Accuracy | Balanced accuracy | Macro F1 |
|---|---:|---:|---:|
| Metadata-only | 0.6571 | 0.2192 | 0.2037 |
| Image-only | 0.8078 | 0.6536 | 0.6545 |
| Multimodal | 0.8111 | 0.6234 | 0.6277 |

Separate reports are in `docs/reports/`, with `gpu_model_comparison_report.md` as the comparison report. The image-only model currently has the strongest primary metric; multimodal fusion has slightly higher accuracy but lower balanced accuracy and macro F1.

## Recommended extensions, not blockers for this mini-project

- Complete a fully scheduled image-only multi-seed replication.
- Complete image-only and multimodal class-imbalance experiments with a longer GPU run window.
- Add external validation and probability calibration.

The mini-project deliverables are complete and validated. The final report distinguishes measured results from recommended extensions and does not claim clinical validity.
