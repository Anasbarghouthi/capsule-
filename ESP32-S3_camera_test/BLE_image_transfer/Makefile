PYTHON ?= python

.DEFAULT_GOAL := help
.PHONY: help test scan photo ble-test ble-scan ble-photo

help:
	@echo BLE camera commands:
	@echo   make test    Run offline transfer tests
	@echo   make scan    Find BLE cameras
	@echo   make photo   Receive one BLE image

test ble-test:
	"$(PYTHON)" -B -m unittest discover -s . -p test_ble_transfer.py

scan ble-scan:
	"$(PYTHON)" -B receive_image.py --scan

photo ble-photo:
	"$(PYTHON)" -B receive_image.py
