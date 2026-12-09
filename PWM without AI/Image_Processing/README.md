# PWM without AI - Image Processing

This project converts RGB images to grayscale, divides each image into configurable
regions, and calculates brightness statistics without using an AI model.

## Project structure

```text
Image_Processing/
|-- source/          Put the original PNG, JPG, or JPEG images here
|-- result/          Numbered grayscale images are written here
|-- main.py          Image-processing program
|-- requirements.txt Python dependencies
`-- README.md
```

## Install

From this directory, run:

```powershell
python -m pip install -r requirements.txt
```

## Configure

Edit these values near the beginning of `main.py`:

```python
ROWS = 4
COLUMNS = 4
DARK_THRESHOLD = 50
BRIGHT_THRESHOLD = 230
```

## Run

1. Copy the original images into `source`.
2. Run:

```powershell
python main.py
```

The program prints statistics for every region and saves the grayscale images as
`result/1.png`, `result/2.png`, and so on. The source images are never modified or
deleted. Existing result files with the same number are replaced on a new run.

## Real dataset samples

The `source` directory contains 13 real images selected from
`full_project/datasets/polyp_v3/images/test`. The selection covers dark, bright,
regional contrast, centre/edge imbalance, side imbalance, vertical imbalance and
balanced exposure. The original dataset files are copied and never modified.

The sample set can be prepared again by running:

```powershell
python prepare_dataset_samples.py
```

The selection measurements and original dataset paths are stored in
`dataset_sample_manifest.csv`.

## Predict PWM duty cycles

After `main.py` creates grayscale images in `result`, run:

```powershell
python pwm_duty_prediction.py --rows 4 --columns 4
```

The script numbers regions from left to right and top to bottom. A darker region
produces a higher initial duty-cycle prediction. The LED configuration is written
to `final result.txt`.

Optional safety limits can be supplied, for example:

```powershell
python pwm_duty_prediction.py --rows 2 --columns 4 --min-duty 10 --max-duty 80
```
