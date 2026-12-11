# YOLO Test Evaluation Summary

- Weights: `C:\Users\TUF\Desktop\Ai model for capsule endoscopy for detection cancer\runs\yolo_polyp\polyp_with_real_negatives\weights\best.pt`
- Data YAML: `C:\Users\TUF\Desktop\Ai model for capsule endoscopy for detection cancer\combined_cancer_detection_dataset_with_negatives\data.yaml`
- Split: `test`
- Image size: `640`

## Metrics

- Precision: `80.73%`
- Recall: `79.8%`
- mAP50: `83.46%`
- mAP50-95: `72.04%`
- mAP75: `75.54%`

## Image-Level Confusion Metrics

- Detection threshold: `0.25`
- Total images: `645`
- Positive images: `495`
- Negative images: `150`
- TP: `479`
- FP: `9`
- FN: `16`
- TN: `141`
- Precision: `98.16%`
- Recall: `96.77%`
- F1-score: `97.46%`
- Accuracy: `96.12%`
- Specificity: `94.0%`

Note: these TP/FP/FN/TN values are image-level metrics. A positive image has at least one polyp label, and a negative image has an empty label file.

## Output Files

- Evaluation folder: `C:\Users\TUF\Desktop\Ai model for capsule endoscopy for detection cancer\runs\yolo_eval\test_with_negatives`
- Use the generated plots from this folder in the project report.
