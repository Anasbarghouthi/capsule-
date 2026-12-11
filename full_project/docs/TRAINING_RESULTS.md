# Training and evaluation results

## Selected run

- Model: YOLO26s object detector
- Run: `runs/training/polyp_yolo26s_v1/`
- Training completed: 100 epochs
- Selected checkpoint: `runs/training/polyp_yolo26s_v1/weights/best.pt`
- Image size: 640
- Training batch size: 8
- Device: NVIDIA GeForce RTX 3060 Laptop GPU

The browser application is pinned to this checkpoint through
`configs/application_model.json`.

## Held-out test results

The test split contains 961 images and 743 labeled polyp boxes. Results are in
`runs/yolo_eval/polyp_yolo26s_v1_test/`.

| Metric | Result |
|---|---:|
| Box precision | 84.56% |
| Box recall | 85.20% |
| mAP50 | 89.63% |
| mAP50-95 | 81.38% |
| mAP75 | 86.12% |

At a 0.25 confidence threshold, the image-level check produced 725 true
positives, 0 false positives, 11 false negatives and 225 true negatives. This
corresponds to 98.51% sensitivity and 100% specificity on this local split.

## Interpretation limits

These measurements describe the prepared local test split. The dataset contains
conventional-endoscopy polyp annotations. It is not a capsule-endoscopy dataset,
does not contain pathology-confirmed cancer labels, and lacks patient/video IDs.
The metrics therefore do not establish clinical cancer-detection performance or
patient-independent generalization. External capsule data and medical review are
required before making either claim.
