# Image Review Interface

The web interface is connected to the trained YOLO model through:

```text
model_web_app.py
```

The server opens the UI and receives images on:

```text
/predict
```

It can automatically use the latest `best.pt` found under `runs`, or you can pass the weights path manually.

## Run

From the project folder:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\model_web_app.py
```

Then open:

```text
http://127.0.0.1:8765
```

To select a specific model:

```powershell
& C:\Users\TUF\AppData\Local\Programs\Python\Python313\python.exe .\model_web_app.py --weights .\runs\yolo_polyp\polyp_with_real_negatives\weights\best.pt
```

## Single Image Review

- Select one endoscopy image.
- Click `Analyze`.
- The UI sends the image to `/predict`.
- The server runs YOLO and returns the assessment, confidence, and bounding boxes.
- The UI draws detected polyp boxes on top of the image.

## Folder Review

- Click `Folder`.
- Select a folder that contains images.
- Click `Analyze Folder`.
- The UI sends images one by one to the model.
- The folder results list shows each image status, detection count, and box coordinates.
- Click `CSV` to export folder results.

## API Response Shape

```json
{
  "mode": "model",
  "verdict": "Polyp / tumor suspected",
  "level": "danger",
  "confidence": 87,
  "detections": [
    {
      "label": "polyp",
      "confidence": 87,
      "box": {
        "x": 0.34,
        "y": 0.28,
        "width": 0.32,
        "height": 0.34
      }
    }
  ]
}
```

Box coordinates are normalized between `0` and `1`.

## Note

This interface is for model testing and decision support only. It is not a final medical diagnosis tool.
