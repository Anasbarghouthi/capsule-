# Project structure

```text
full_project/
├── README.md
├── model_web_app.py
├── configs/
│   ├── application_model.json
│   └── training_plan.json
├── datasets/
│   └── polyp_v3/
│       ├── data.yaml
│       ├── manifest.csv
│       ├── images/{train,val,test}/
│       ├── labels/{train,val,test}/
│       ├── masks/{train,val,test}/
│       └── reports/
├── scripts/
│   ├── check_training_readiness.py
│   ├── prepare_training_dataset.py
│   ├── test_preparation.py
│   ├── train_yolo_model.py
│   └── test_yolo_model.py
├── web_interface/
├── docs/
├── .venv/                 generated local environment
└── runs/                  generated training/evaluation artifacts
```

`../old_data_trash/` holds the previous models, superseded dataset version,
historical combined/source data, demo set, historical scripts and historical
documentation. Nothing there is required by the active training run, except that
`prepare_training_dataset.py` can use the archived combined source to reproduce a
future dataset version.

