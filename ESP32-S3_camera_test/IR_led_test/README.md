# Infrared LED hardware test

This feature contains a separate Arduino sketch for checking the DFR1154's
built-in infrared LEDs.

- `firmware/test_infrared_leds/test_infrared_leds.ino` holds the infrared
  LEDs on using GPIO47.
- `Makefile` shows the available commands. Run `make build` to compile
  using the Arduino IDE CLI in the current Windows user's local Programs
  folder. If Arduino is installed elsewhere, pass its path with
  `make build ARDUINO_CLI="C:/path/to/arduino-cli.exe"`.

Open the sketch in Arduino IDE, select **ESP32S3 Dev Module**, and upload it.
An infrared-sensitive camera can help check the light. Uploading this test
replaces the firmware currently on the board. Re-upload the USB camera, BLE
camera, or illumination-controller sketch to return to that feature.

This is a hardware-only test; it does not transfer images to the computer.
