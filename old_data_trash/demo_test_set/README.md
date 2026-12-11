# Demonstration test set

This folder contains 200 mixed images intended for interface demonstrations:

- 100 images whose source labels contain no target polyp
- 100 images whose source labels contain at least one polyp

| File | Purpose | Produces |
|---|---|---|
| `test_001.jpg` through `test_200.jpg` | Inputs for image or folder prediction | Model predictions in the UI or exported CSV |
| `manifest.csv` | Hidden source ground truth and provenance used after a demo | Comparison data; it is not sent to the model |

This is a convenience demo set, not an independent medical test set. It was
sampled from project data and must not be used to claim generalization or clinical
performance.

