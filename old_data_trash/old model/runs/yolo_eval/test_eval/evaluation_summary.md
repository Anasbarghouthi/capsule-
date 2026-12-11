# YOLO Test Evaluation Summary

> Legacy positive-only evaluation. Do not use this file for the final report confusion matrix because it has `0` negative images. Use `runs/yolo_eval/test_with_negatives/evaluation_summary.md` for the final results.

- Weights: `C:\Users\TUF\Desktop\Ai model for capsule endoscopy for detection cancer\runs\yolo_polyp\polyp_with_real_negatives\weights\best.pt`
- Data YAML: `C:\Users\TUF\Desktop\Ai model for capsule endoscopy for detection cancer\combined_cancer_detection_dataset\data.yaml`
- Split: `test`
- Image size: `640`

## Metrics

- Precision: `82.36%`
- Recall: `79.56%`
- mAP50: `84.12%`
- mAP50-95: `72.62%`
- mAP75: `76.04%`

## Image-Level Confusion Metrics

- Detection threshold: `0.25`
- Total images: `495`
- Positive images: `495`
- Negative images: `0`
- TP: `479`
- FP: `0`
- FN: `16`
- TN: `0`
- Precision: `100.0%`
- Recall: `96.77%`
- F1-score: `98.36%`
- Accuracy: `96.77%`
- Specificity: `N/A%`

Note: these TP/FP/FN/TN values are image-level metrics. A positive image has at least one polyp label, and a negative image has an empty label file.

## Output Files

- Evaluation folder: `C:\Users\TUF\Desktop\Ai model for capsule endoscopy for detection cancer\runs\yolo_eval\test_eval`
- Do not use this folder for the final report confusion matrix. Use `runs/yolo_eval/test_with_negatives` instead.
