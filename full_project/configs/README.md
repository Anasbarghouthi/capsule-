# Configuration files

| File | Purpose | Produces |
|---|---|---|
| `application_model.json` | Pins the checkpoint used by `model_web_app.py` and records its version/status | Deterministic model selection when the app starts |
| `training_plan.json` | Records the authorized YOLO26s run settings and scope | Reviewable plan; it does not execute training by itself |
| `environment.json` | Records the isolated Python, CUDA, GPU and framework versions | Reproducible environment evidence |

Update `application_model.json` only after a new model passes the agreed
evaluation. Keep its path relative to the project root so the project remains
portable.
