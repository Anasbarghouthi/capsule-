# Legacy workflow

The older project workflow trained and evaluated YOLO on
`combined_cancer_detection_dataset_with_negatives/` and selected the newest
`best.pt` under `runs/`. That automatic selection is no longer used by the root
application; `configs/application_model.json` now pins a specific archived model.

The complete pre-restructure documentation and scripts are preserved under
`old model/docs/` and `old model/scripts/`. Use those copies only to reproduce the
old results. Their dataset paths, CPU training configuration, and fine-tuning
instructions are not the approved plan for the next model.

Historical sequence:

1. Convert the local segmented-polyp data to YOLO.
2. Merge it with PolypDB and remove exact duplicates.
3. Add 1,500 Kvasir normal landmark images as empty-label negatives.
4. Fine-tune a YOLOv8n checkpoint.
5. Evaluate on the historical image-level split.
6. Serve the resulting `best.pt` through the browser interface.

The new preparation keeps these results for comparison while documenting that
the data is conventional endoscopy, the label is `polyp`, and patient/video
independence was not established.

