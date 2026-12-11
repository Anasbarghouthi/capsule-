# Full project: conventional-endoscopy polyp detection

This directory contains everything required to audit the active dataset, train and
evaluate the new model, and run the browser interface. Historical and superseded
material is outside this directory in `../old_data_trash/`.

## Current scope

The active data contains conventional-endoscopy images with one object-detection
class: `polyp`. It does not contain pathology-confirmed cancer labels and is not a
capsule-endoscopy dataset. The new run is therefore an exploratory polyp detector,
not a clinical cancer system.

## Directory map

| Path | Purpose | Output |
|---|---|---|
| `datasets/polyp_v3/` | Audited, self-contained active dataset | Train/validation/test images, labels, masks, manifest, audit reports |
| `scripts/` | Preparation checks, training and evaluation | Readiness report, model runs and evaluation reports |
| `configs/training_plan.json` | Fixed settings for the authorized run | Reviewable training configuration |
| `configs/application_model.json` | Checkpoint selected by the application | Deterministic inference model path |
| `model_web_app.py` | Local inference HTTP server | `/predict` API and the browser app |
| `Start Model App.vbs` | Double-click Windows launcher | Starts the server invisibly and opens the browser |
| `Stop Model App.vbs` | Double-click Windows stop action | Stops the hidden server process |
| `run_all.ps1` | One-command Windows workflow | Checks, new training run, evaluation, model selection and web app |
| `web_interface/` | HTML, CSS and JavaScript frontend | Single-image/folder review and CSV export |
| `docs/` | Current documentation and provenance | Human-readable project records |
| `.venv/` | Isolated Python environment | Project-specific packages; ignored by Git |
| `runs/` | Created by training/evaluation | Weights, metrics, plots and configuration |

## Verified data

- Total images: 6,434
- Positive images: 4,934
- Negative images: 1,500
- Training: 4,507
- Validation: 966
- Test: 961
- YOLO boxes: 5,005
- Exact duplicate/similarity groups do not cross splits

Patient/video identifiers are unavailable, so the split is provisional rather
than proven patient-independent.

## Use without PowerShell

Double-click `Start Model App.vbs`. The server starts without a console window
and the browser opens automatically at `http://127.0.0.1:8765`. Double-click
`Stop Model App.vbs` when finished. Runtime messages are saved in
`runs/app.log`.

## Commands

From PowerShell opened in this `full_project` directory, the complete workflow is:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_all.ps1
```

This creates a unique run name, so it does not overwrite an earlier model. It
starts the interface after training and evaluation finish. Open
`http://127.0.0.1:8765` and press `Ctrl+C` in PowerShell to stop the server.

The individual commands are:

```powershell
# Verify files and environment
& .\.venv\Scripts\python.exe scripts\check_training_readiness.py

# Run preparation tests
& .\.venv\Scripts\python.exe scripts\test_preparation.py

# Train with the authorized defaults
& .\.venv\Scripts\python.exe scripts\train_yolo_model.py --test-after

# Re-evaluate the newest trained best.pt
& .\.venv\Scripts\python.exe scripts\test_yolo_model.py

# Run the UI using configs/application_model.json
& .\.venv\Scripts\python.exe model_web_app.py
```

Read `scripts/README.md` for what every executable produces and
`docs/TRAINING_PREPARATION.md` for the dataset limitations.

## Completed model

The `polyp_yolo26s_v1` run completed all 100 epochs. Its selected `best.pt` is
used by the browser application. Held-out test results were 89.63% mAP50 and
81.38% mAP50-95. See `docs/TRAINING_RESULTS.md` for the full evaluation and its
interpretation limits.
