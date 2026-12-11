# USB camera image transfer

Capture normal and infrared photos from the DFR1154 camera over USB. This
feature contains its firmware, computer-side programs, and offline tests.

## Files

- `firmware/camera_usb_capture/camera_usb_capture.ino`: camera firmware.
  Keep the accompanying infrared `.cpp` and `.h` files with the sketch.
- `capture_images.py`: normal capture and shared USB receiver.
- `capture_night_vision_images.py`: capture with infrared lighting.
- `control_infrared_leds.py` and `disable_night_vision.py`: manual LED control.
- `test_usb_transfer.py`: offline protocol tests; no camera required.
- `requirements.txt`: Python packages for this feature.
- `Makefile`: commands for USB capture and testing.

## Setup and commands

Connect a USB-C data cable and upload the sketch using Arduino IDE. Select
**ESP32S3 Dev Module**, **Hardware CDC and JTAG**, **16MB Flash**, and
**OPI PSRAM**. Uploading replaces the firmware currently on the board. Close
Arduino Serial Monitor before running the PC commands.

Open PowerShell in this `USB_image_transfer` folder:

```powershell
python -m pip install -r requirements.txt
make test
make ports
make photo PORT=COM5
make night PORT=COM5
make ir-on PORT=COM5
make ir-off PORT=COM5
```

Replace `COM5` with the camera's port. Add `COUNT=3` to a capture command
for three photos. Manual infrared lighting remains on until switched off or
the board is reset.

Photos are saved as timestamped JPEGs under
`Data/images/project_files/ESP32-S3_camera_test/images/`. The project root's
`data_paths.json` controls the Data location.

See the [detailed USB setup guide](../../Doc/ESP32_camera_reference/USB_Setup.txt)
for board settings and troubleshooting.
