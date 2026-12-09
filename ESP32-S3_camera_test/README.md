# ESP32-S3 Camera Test

Capture normal and infrared photos from the DFRobot DFR1154 over USB. Both modes use the same Arduino sketch. Choose the capture mode by running its Python script.

## What each file does

| File | Purpose |
| --- | --- |
| [camera_usb_capture.ino](camera_usb_capture/camera_usb_capture.ino) | Arduino sketch. Sets camera pins and resolution, captures frames, and transfers them to the laptop in USB blocks. |
| [night_vision_leds.cpp](camera_usb_capture/night_vision_leds.cpp) | Controls the built-in infrared LEDs on GPIO47. It turns them on for a night-vision capture and off before transfer. |
| [night_vision_leds.h](camera_usb_capture/night_vision_leds.h) | Declares the LED functions used by the Arduino sketch. |
| [capture_images.py](capture_images.py) | Takes normal photos. It also contains the shared USB receiver and JPEG saving code used by both scripts. |
| [capture_night_vision_images.py](capture_night_vision_images.py) | Takes night-vision photos with the built-in infrared LEDs. |
| [disable_night_vision.py](disable_night_vision.py) | Switches off the infrared LEDs, including manual illumination, without taking a photo. |
| [control_infrared_leds.py](control_infrared_leds.py) | Turns the built-in infrared LEDs on or off without taking a photo. |
| [test_infrared_leds.ino](test_infrared_leds/test_infrared_leds.ino) | Standalone Arduino hardware test that holds the built-in infrared LEDs on through GPIO47. |
| [requirements.txt](requirements.txt) | Lists the Python packages for USB serial and image encoding. |
| [USB_Setup.txt](USB_Setup.txt) | Explains the USB connection, Arduino IDE settings, and troubleshooting. |
| `images/` | Holds the saved JPEGs. Night-vision filenames start with `capture_ir_`. |

## Run either capture mode

Follow [USB_Setup.txt](USB_Setup.txt) and upload the sketch from its folder with both LED files alongside it. Close Arduino Serial Monitor, then run these commands in PowerShell from this project folder.

```powershell
python -m pip install -r requirements.txt
python .\capture_images.py --list-ports
python .\capture_images.py --port COM5 --count 3
python .\capture_night_vision_images.py --port COM5 --count 3
python .\disable_night_vision.py --port COM5
```

Replace `COM5` with the camera's port. Both scripts save photos in `images/` and report the actual resolution and elapsed time. To change the resolution, edit `FRAME_SIZE` in the Arduino sketch and upload it again.

To take a normal photo after using manual IR illumination, run `disable_night_vision.py` first, then `capture_images.py`.

## Control the infrared LEDs manually

```powershell
python .\control_infrared_leds.py --port COM5 on
python .\control_infrared_leds.py --port COM5 off
```

The LEDs stay on after an `on` command until you send `off` or reset the board. Both capture scripts respect manual illumination. Turn it off before recording a normal-light comparison.

## Test the LEDs directly

Open `test_infrared_leds/test_infrared_leds.ino` in Arduino IDE, select **ESP32S3 Dev Module**, and upload it. The infrared LEDs stay on while the test sketch is running. View the LEDs with an infrared-sensitive camera to check that they emit light. A phone camera may work if it can see the light from a TV remote.

Upload `camera_usb_capture/camera_usb_capture.ino` again to resume USB image capture.
