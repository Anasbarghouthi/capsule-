# Project Structure

The project is organized as follows:

```text
.
├── model_web_app.py
├── scripts/
│   ├── add_negative_images_to_dataset.py
│   ├── build_combined_cancer_dataset.py
│   ├── create_one_problem_set.py
│   ├── split_capsule_cancer_data.py
│   ├── test_one_problem_folder.py
│   ├── test_yolo_model.py
│   └── train_yolo_model.py
├── docs/
│   ├── README.md
│   ├── README_DATA_PREPARATION.md
│   ├── README_MODEL_TRAINING.md
│   ├── README_UI.md
│   └── DATASET_SOURCES.md
├── web_interface/
├── combined_cancer_detection_dataset/
├── combined_cancer_detection_dataset_with_negatives/
├── kvasir-dataset/
└── runs/
```

## Main Commands

Run the web interface:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\model_web_app.py
```

Check the corrected dataset:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --data .\combined_cancer_detection_dataset_with_negatives\data.yaml --check-only
```

Fine-tune from the old best model instead of training from scratch:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\train_yolo_model.py --data .\combined_cancer_detection_dataset_with_negatives\data.yaml --model .\runs\detect\runs\yolo_polyp\polyp_combined\weights\best.pt --epochs 20 --imgsz 640 --batch 8 --name polyp_with_real_negatives --freeze 10
```

Evaluate the final model on the test set with positive and negative images:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\scripts\test_yolo_model.py
```
