# Dataset With Negative Images

This dataset was created by copying the original YOLO polyp dataset and adding real negative images.

## Why this is needed

The first dataset mainly contained positive polyp images. That can make the detector over-predict polyps because it does not see enough examples of images where no polyp exists.

## YOLO negative-image rule

A negative image must have a matching `.txt` label file, but that label file must be empty. This tells YOLO that the image contains no target object.

## Added Negative Images

- Negative source classes: normal-cecum, normal-pylorus, normal-z-line
- Total negative images added: 1500
- Train negatives: 1050
- Validation negatives: 300
- Test negatives: 150

## Training File

Use:

```text
combined_cancer_detection_dataset_with_negatives\data.yaml
```
