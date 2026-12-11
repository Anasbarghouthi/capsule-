# Historical positive-only dataset

This is the earlier merged conventional-endoscopy polyp dataset. It is retained
as source history and is not the active prepared training candidate.

| Path | Purpose |
|---|---|
| `images/{train,val,test}` | Positive endoscopy images |
| `labels/{train,val,test}` | YOLO `polyp` bounding boxes |
| `masks/{train,val,test}` | Source segmentation masks |
| `data.yaml` | Historical YOLO dataset mapping |
| `combined_manifest.csv` | Provenance, original identifiers, dimensions, boxes, and hashes |
| `combined_report.md` | Counts and the historical merge method |

This directory was the input to the negative-image builder. The active audited
candidate is `../datasets/polyp_v3/`.

