ARDUINO_CLI ?= $(LOCALAPPDATA)/Programs/Arduino IDE/resources/app/lib/backend/resources/arduino-cli.exe
FQBN ?= esp32:esp32:esp32s3:USBMode=hwcdc,CDCOnBoot=cdc,FlashSize=16M,PSRAM=opi

.DEFAULT_GOAL := help
.PHONY: help build

help:
	@echo IR LED test:
	@echo   Open firmware/test_infrared_leds/test_infrared_leds.ino in Arduino IDE.
	@echo   make build compiles the sketch using the Arduino IDE CLI.
	@echo Uploading firmware is done separately in Arduino IDE.

build:
	"$(ARDUINO_CLI)" compile --fqbn "$(FQBN)" firmware/test_infrared_leds
