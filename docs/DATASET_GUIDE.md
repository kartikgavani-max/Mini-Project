# HAM10000 Dataset Guide

## Official source

Use the official Harvard Dataverse record:

- Dataset DOI: https://doi.org/10.7910/DVN/DBW86T
- Dataset article: *The HAM10000 dataset, a large collection of multi-source dermatoscopic images of common pigmented skin lesions*.

The dataset is intended for research use. Review the current license and terms on the official record before redistribution.

## Expected local layout

After download and extraction, the project expects:

```text
data/raw/ham10000/
  HAM10000_metadata.csv
  HAM10000_images_part_1/
    ISIC_....jpg
  HAM10000_images_part_2/
    ISIC_....jpg
```

The image folders may have different names. The audit searches recursively, so the critical requirements are:

- the metadata filename matches `paths.metadata_csv` in `configs/default.yaml`;
- every image filename stem equals its `image_id` value;
- image stems are unique across the raw directory.

## Automated download

First inspect the current official file list and total size:

```powershell
python scripts/download_ham10000.py --list-only
```

After confirming storage and network capacity:

```powershell
python scripts/download_ham10000.py --yes
```

The script uses the Harvard Dataverse API, downloads only the HAM10000 metadata and image archives, validates ZIP extraction paths, and removes ZIP files after extraction unless `--keep-zips` is supplied.

## Audit

Run:

```powershell
python scripts/audit_dataset.py --config configs/default.yaml
```

The audit verifies:

- required metadata columns;
- allowed diagnosis codes;
- one diagnosis per `lesion_id`;
- image-file matching;
- duplicate image IDs and duplicate image stems;
- record, image and lesion counts;
- class distribution;
- missing age, sex and localization values.

Outputs:

```text
data/processed/dataset_audit.json
data/processed/metadata_indexed.csv
```

Do not continue to splitting if any image is missing.

## Leakage-safe splitting

Run:

```powershell
python scripts/create_splits.py --config configs/default.yaml
```

This performs stratified splitting at the lesion level. Every image sharing a `lesion_id` remains in exactly one of train, validation or test.

The split files are permanent experimental inputs. Do not regenerate them for each model or after seeing test results.

## Synthetic smoke-test data

Synthetic data is only for checking whether the code runs. It is not valid scientific evidence.

```powershell
python scripts/make_synthetic_dataset.py
```

To use it, copy `configs/default.yaml` to a temporary config and change:

```yaml
paths:
  raw_dir: data/raw/synthetic_ham10000
  metadata_csv: data/raw/synthetic_ham10000/HAM10000_metadata.csv
```

