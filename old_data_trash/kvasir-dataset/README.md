# Local Kvasir folders

These eight class folders are a historical local copy of the Kvasir conventional
endoscopy dataset. The previous preparation selected `normal-cecum`,
`normal-pylorus`, and `normal-z-line` as 1,500 empty-label negative examples.

The remaining folders were not added to the current single-class polyp detector.
Folder membership is an image-level class label; it does not provide a polyp
bounding box. These images are conventional endoscopy, not capsule endoscopy.

This folder is source material and produces nothing by itself. Its selected
images were copied into `combined_cancer_detection_dataset_with_negatives/`,
which was then audited into `datasets/polyp_v3/`.

