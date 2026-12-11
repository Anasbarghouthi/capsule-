# Historical combined source with negatives

This 6,434-image conventional-endoscopy dataset is the direct input to the new
audit pipeline. It remains unchanged so the preparation is reproducible.

| Path | Purpose |
|---|---|
| `images/{train,val,test}` | Historical image splits |
| `labels/{train,val,test}` | YOLO polyp labels; empty files denote no target polyp |
| `masks/{train,val,test}` | Available positive masks |
| `data.yaml` | Historical YOLO mapping |
| `combined_manifest.csv` | Positive-image provenance and hashes |
| `negative_manifest.csv` | Negative-image provenance and selected Kvasir class |
| `combined_report.md` | Report copied from the positive dataset |
| `NEGATIVE_DATASET_REPORT.md` | Negative-image construction report |

Do not modify this source in place. Run `scripts/prepare_training_dataset.py` with
a new output version to reproduce or revise the audit. The active result is
`../datasets/polyp_v3/`.

