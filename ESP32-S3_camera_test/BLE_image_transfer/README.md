# BLE camera image test

This separate experiment transfers **one camera image** from the DFR1154 to a
computer over Bluetooth Low Energy (BLE). The USB feature is in
`../USB_image_transfer/`.

## Files

- `firmware/ble_camera/ble_camera.ino`: BLE camera firmware.
- `receive_image.py`: computer-side BLE scanner and image receiver.
- `test_ble_transfer.py`: offline tests; no hardware required.
- `requirements.txt`: computer-side Python packages.
- `Makefile`: commands for scanning, capture, and offline tests.

## Setup

1. Enable Bluetooth on the computer. From this `BLE_image_transfer` folder, install
   the receiver packages if needed:

   ```powershell
   python -m pip install -r requirements.txt
   ```

2. In Arduino IDE, open `firmware/ble_camera/ble_camera.ino`. This sketch
   targets **Arduino ESP32 core 4.x**, including version 4.0.0 on this PC.
   Select **ESP32S3 Dev Module**, **Hardware CDC and JTAG**, **USB CDC On Boot
   Enabled**, **16MB Flash**, and **OPI PSRAM**.
3. Upload the sketch and leave the board powered. Uploading it replaces the
   firmware currently on the board. To restore USB capture or automatic
   illumination control, re-upload the corresponding previous sketch.

## Test and capture

From PowerShell in `BLE_image_transfer`:

```powershell
make test           # Offline protocol tests
make scan           # Look for CapsuleCamera over BLE
make photo          # Receive and save one image
```

If more than one matching camera appears, select an address printed by the scan:

```powershell
python receive_image.py --address YOUR_CAMERA_ADDRESS
```

The receiver saves a timestamped PNG under the configured Data folder:

```text
Data/images/project_files/ESP32-S3_camera_test/BLE_image_transfer/images/
```

The receiver requests small numbered chunks and checks the complete frame's
CRC32 before saving. Failed or incomplete transfers are not saved as images.
This first test uses a small 160 × 120 RGB565 frame. BLE may be slow; this is
not video streaming.

This initial test uses an open, unencrypted BLE service. Connect only one
computer at a time; simultaneous clients are not coordinated. Use
non-sensitive test images in a controlled environment.
The sketch does not implement the USB photo protocol, infrared controls, or
automatic illumination control.

## Troubleshooting

- If scanning fails, enable Bluetooth and check the computer's permissions.
- If no camera appears, check that the BLE sketch is uploaded, the board has
  power, and the computer is in range. Its advertised name is `CapsuleCamera`.
- Arduino Serial Monitor at 115200 baud shows initial camera and BLE status.
  The receiver reports timeouts, invalid frames, and checksum errors.
- Offline tests verify computer-side protocol logic. A real transfer still
  needs the flashed board and a Bluetooth connection.

References: [Arduino ESP32 BLE documentation](https://docs.espressif.com/projects/arduino-esp32/en/latest/libraries/ble.html)
and [Bleak client documentation](https://bleak.readthedocs.io/en/stable/api/client.html).
