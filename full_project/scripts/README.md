# Active scripts

| File | What it does | Inputs | Outputs |
|---|---|---|---|
| `check_training_readiness.py` | Revalidates image hashes, YOLO labels, image/label pairing, split isolation, CUDA and installed packages | `datasets/polyp_v3/` and current Python environment | `datasets/polyp_v3/reports/readiness.json`; never trains |
| `test_preparation.py` | Tests invalid-label rejection and explicit application checkpoint selection | Preparation functions and app configuration | Terminal unit-test result; never trains |
| `prepare_training_dataset.py` | Rebuilds an audited dataset version from the archived combined source | By default `../../old_data_trash/combined_cancer_detection_dataset_with_negatives/` | A new `datasets/<version>/`; refuses to overwrite and never trains |
| `train_yolo_model.py` | Checks the dataset and fine-tunes YOLO26s with early stopping | Active `data.yaml`, pretrained `yolo26s.pt`, GPU | `runs/training/polyp_yolo26s_v1/` including `best.pt`, `last.pt`, CSV, plots and settings; can also test after training |
| `test_yolo_model.py` | Evaluates box metrics and image-level positive/negative behavior | New `best.pt` and active test split | `runs/yolo_eval/polyp_yolo26s_v1_test/` with plots, JSON and Markdown summary |

Historical data-building and demo scripts are preserved in
`../../old_data_trash/historical_scripts/`.

The project-level `../run_all.ps1` runs the checks, training, held-out test,
checkpoint selection and web application in order. Each new invocation uses a
timestamped run directory and preserves earlier results.
