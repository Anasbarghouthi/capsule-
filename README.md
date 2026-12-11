# Capsule Endoscopy Research Project

This repository brings together an endoscopy image-detection model, camera and
illumination-control experiments, and a 3D-printed test track. This README is a
map for finding the relevant component and its starting point.

**Research scope:** the current detection dataset contains conventional
endoscopy images labeled for polyps. It is not a capsule-endoscopy dataset and
does not establish pathology-confirmed cancer detection. The model and
hardware experiments are research prototypes, not clinical tools.

## Find what you need

| I want to… | Start here |
| --- | --- |
| Run the polyp-detection interface | `full_project/Start Model App.vbs`; stop it with `full_project/Stop Model App.vbs` |
| Check, train, or evaluate the detector | `full_project/scripts/` and `full_project/README.md` |
| Find the dataset, videos, or results | The sibling `Data/` folder and `DATA_LOCATIONS.md` |
| Change the common data location | `data_paths.json`; the Python helper is `project_data_paths.py` |
| Calculate LED brightness and PWM from an image | `PWM_AI_Model/01 Start PWM App.bat` |
| Work on the earlier trained PWM model | `PWM_AI_Model/trained_model/` |
| Run the ESP32 illumination controller | `illumination_control_system/illumination_control_system.ino` |
| Capture an image from the camera | `ESP32-S3_camera_test/USB_image_transfer/` |
| Test camera image transfer over BLE | `ESP32-S3_camera_test/BLE_image_transfer/README.md` |
| Test infrared LEDs | `ESP32-S3_camera_test/IR_led_test/README.md` |
| Process images and predict PWM without AI | `PWM without AI/Image_Processing/` |
| Find the 3D-printed track | `3D_printing/scaled_prototype_v4/` and `3D_printing/README.md` |
| Find the illumination test video | `Data/Videos/Tests/GI illumination and motion trials.mp4` |
| Find standalone reports and documents | `Doc/` |
| Find older datasets, models, or scripts | `old_data_trash/` and `Data/images/project_files/old_data_trash/` |

## Project map

```text
Graduait Project/
├── Ai model for capsule endoscopy for detection cancer/  ← this Git repository
│   ├── README.md                     Project map and starting points
│   ├── data_paths.json               Location of the sibling Data folder
│   ├── project_data_paths.py         Shared Python path helper
│   ├── DATA_LOCATIONS.md             Detailed data layout and migration notes
│   ├── Doc/                          Standalone PDF reports, source files and guides
│   ├── full_project/                 Detector, training scripts and web app
│   │   ├── scripts/                  Dataset checks, training and evaluation
│   │   ├── web_interface/            Browser interface
│   │   ├── configs/                  Training plan and selected model
│   │   ├── docs/                     Dataset sources and training results
│   │   └── runs/                     Existing model weights and run metadata
│   ├── PWM_AI_Model/                 Image-to-PWM app and earlier TinyML model
│   ├── illumination_control_system/  ESP32/PCA9685 illumination sketch
│   ├── ESP32-S3_camera_test/         USB, BLE and infrared LED test folders
│   ├── PWM without AI/               Grayscale and regional PWM calculations
│   ├── 3D_printing/                  Colon-track designs, STL and Blender files
│   ├── GI illumination experiment/   Video-generation code and trial timestamps
│   ├── old_data_trash/               Historical code, metadata and model artifacts
│   └── repair_capcut_paths.py        Relinks CapCut project 1211 after a data move
└── Data/                             Sibling data folder, outside this Git repository
    ├── images/project_files/         Images, masks, datasets and generated plots
    └── Videos/
        ├── SubVideos/                Three source endoscopy videos
        └── Tests/                    Illumination and motion test video
```

The folder names above reflect the local environment. The sibling `Data/`
folder and a local Python virtual environment are not included automatically
when this repository is pushed or cloned. Arrange access to the required data
and update `data_paths.json` on a new computer. Project files must also be
committed to Git before they appear on the remote repository.

## Images, datasets, and videos

The active detector dataset is under
`Data/images/project_files/full_project/datasets/polyp_v3/`. The existing
split contains 4,507 training images, 966 validation images, and 961 test
images. Labels, masks, and the manifest remain with the dataset. Patient and
video independence has not been established.

The PWM source images and generated dataset are under
`Data/images/project_files/PWM_AI_Model/trained_model/`. USB captures default
to `Data/images/project_files/ESP32-S3_camera_test/images/`; BLE captures
default to `Data/images/project_files/ESP32-S3_camera_test/BLE_image_transfer/images/`.
Training and evaluation plots for new detector runs default to
`Data/images/project_files/full_project/runs/`, together with their weights
and other run files. The all-in-one training launcher uses the same location.
Web-app uploads are processed in memory. Paths explicitly chosen by the user
can override these defaults.

Each camera feature folder has its own firmware, files and Makefile. Open the
folder and run `make` to see the available commands.

The illumination test video has dark and bright regions, moving glare,
exposure changes, and motion tests. Use
`GI illumination experiment/Trial timestamps.txt` to locate each case. The
video was also appended to local CapCut project `1211`. If the Data folder
moves again, update `data_paths.json`, close CapCut, and run
`python repair_capcut_paths.py` to relink that project.

## Reports and documents

Standalone reports and their editable source files are in `Doc/`:

- [AI and mathematical brightness report](Doc/AI_vs_Mathematical_Brightness_Report.pdf)
- [HUSKYLENS K210 report](Doc/HUSKYLENS_K210_Simple_Report.pdf)
- [HUSKYLENS, K210, and ADALM-PLUTO system guide](Doc/HUSKYLENS_K210_ADALM_PLUTO_System_Guide.html)
- [K210 and ADALM-PLUTO integration guide](Doc/K210_ADALM_PLUTO_Integration_Guide.html)
- [Data folder link](Doc/Data_link.txt)

Python bytecode caches are generated automatically and excluded from new Git
commits. The Python virtual environment is managed separately.

## Common commands

Run these from the repository root in PowerShell. The detector commands below
use the existing Windows virtual environment when available.

```powershell
# Check the active dataset and image/label splits without training
& .\full_project\.venv\Scripts\python.exe .\full_project\scripts\train_yolo_model.py --check-only

# Run the detector preparation tests
& .\full_project\.venv\Scripts\python.exe .\full_project\scripts\test_preparation.py

# Run the general PWM controller tests
python .\PWM_AI_Model\verify_pwm_controller.py

# List camera serial ports
python .\ESP32-S3_camera_test\USB_image_transfer\capture_images.py --list-ports
```

Training and evaluation commands, dependencies, hardware setup, and the
limitations of the completed model are described in the component READMEs and
`full_project/docs/`. Hardware capture requires the appropriate sketch,
packages, and serial port. Selecting a file or supplying a command-line path
can intentionally override a script's default location.

## Git and the README

This root `README.md` is the project landing page for Git hosting services.
Commit changes to it as part of your normal Git workflow; subsequent commits
retain it until it is changed or removed. A push sends commits, so edits and
other project files must be committed before they appear remotely.

`media_migration_manifest.json` and `media_migration_removed.jsonl` are local
records of the media move. Review large data, generated artifacts, and any
sensitive material before choosing what to add to a public repository.
