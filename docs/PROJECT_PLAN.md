# Project Plan

## Approved title

Multimodal Skin Lesion Classification Using Dermoscopic Images Clinical Metadata and Explainable AI

## Final scope

The project will build and compare image-only, metadata-only and image-plus-metadata models using HAM10000. It will then study class imbalance and controlled missing metadata, explain selected predictions with Grad-CAM, and expose the final research model through a Streamlit demonstration.

Cross-attention, knowledge graphs, graph neural networks and ensembles are optional extensions after the core protocol succeeds.

## Work packages

| Package | Output | Completion evidence |
| --- | --- | --- |
| WP1 Literature | Verified literature matrix | DOI, full-text status, methods and limitations recorded |
| WP2 Data | Audit and permanent splits | Audit JSON, indexed metadata and three split CSVs |
| WP3 Baselines | Image and metadata models | Checkpoints, logs and validation metrics |
| WP4 Fusion | Multimodal model | Checkpoint and fair baseline comparison |
| WP5 Robustness | Imbalance and missingness analysis | Experiment tables, predictions and confusion matrices |
| WP6 Explainability | Grad-CAM evidence | Correct and incorrect examples with interpretation notes |
| WP7 Application | Streamlit research demo | End-to-end local demonstration |
| WP8 Reporting | Review and final report package | Reproducible commands, tables, figures and limitations |

## Team allocation

| Member | Primary responsibility | Shared responsibility |
| --- | --- | --- |
| Member 1 | Literature, dataset audit and splits | Review all model assumptions |
| Member 2 | Image baseline and training pipeline | Reproduce evaluation results |
| Member 3 | Metadata and multimodal models | Missing-metadata experiments |
| Member 4 | Metrics, Grad-CAM, app and report integration | Review data leakage and claims |

Every team member must be able to explain the complete pipeline.

## Definition of done

The project is complete when:

- the official dataset passes the audit;
- the split is lesion-level and leakage-free;
- all three core models train and produce saved checkpoints;
- evaluation uses the same fixed test set;
- imbalance and missingness experiments are documented;
- selected predictions have Grad-CAM evidence;
- the Streamlit app loads a trained checkpoint and produces a prediction;
- the final report distinguishes measured results from published results;
- the app and report carry the research-only disclaimer;
- another team member can reproduce the pipeline from the documented commands.

