# Archived and unnecessary project material

This directory contains files that are not required by the active training or
application under `../full_project/`. They are retained for recovery,
reproducibility, and comparison; nothing was permanently deleted.

| Path | Why it is archived | Contents |
|---|---|---|
| `old model/` | Superseded by the new YOLO26s run | Previous weights, runs, reports, app snapshot and SHA-256 inventory |
| `datasets/polyp_v2/` | Superseded split with an overly broad similarity chain | Earlier materialized data and reports |
| `combined_cancer_detection_dataset/` | Positive-only intermediate duplicated by later data | Images, YOLO labels, masks and manifest |
| `combined_cancer_detection_dataset_with_negatives/` | Reproducibility source duplicated by active `polyp_v3` | 6,434-image historical combined dataset |
| `kvasir-dataset/` | Historical source copy; selected images already exist in active data | Eight conventional-endoscopy class folders |
| `demo_test_set/` | Demo convenience set sampled from project data | 200 images and hidden manifest |
| `historical_scripts/` | Not needed for active training | Old dataset builders, demo tools and archive helper |
| `historical_docs/` | Superseded by current documentation | Old preparation/training workflow notes |
| `yolov8n.pt` | Older pretrained checkpoint | YOLOv8 nano weights |

The active project is `../full_project/`. The archived combined source remains
available to `full_project/scripts/prepare_training_dataset.py` when explicitly
rebuilding a future dataset version.

