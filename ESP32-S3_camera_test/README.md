# ESP32-S3 camera features

Choose the folder for the feature you want:

| Folder | Purpose |
| --- | --- |
| [USB_image_transfer](USB_image_transfer/README.md) | Capture and transfer camera photos over USB. |
| [BLE_image_transfer](BLE_image_transfer/README.md) | Test transferring a camera image over Bluetooth Low Energy. |
| [IR_led_test](IR_led_test/README.md) | Test the board's infrared LEDs. |

Open the chosen folder and run `make` to see its commands. Each folder has
its own firmware and instructions. Uploading a sketch replaces the firmware
currently on the board.

The image-transfer features use the main project's `data_paths.json` to find
the shared Data folder.
