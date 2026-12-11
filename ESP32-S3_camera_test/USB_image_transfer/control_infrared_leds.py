"""Turn the DFR1154's built-in infrared LEDs on or off without taking a photo."""

import argparse
from time import monotonic

if __package__:
    from .capture_images import open_camera_port
else:
    from capture_images import open_camera_port


def set_infrared_leds(port, enabled):
    """Send a command and wait for the firmware to confirm the new state."""
    command = b"I" if enabled else b"O"
    expected = b"CAMIR ON" if enabled else b"CAMIR OFF"
    if port.write(command) != len(command):
        raise RuntimeError("The LED command could not be sent.")

    deadline = monotonic() + 5
    line = bytearray()
    while monotonic() < deadline:
        byte = port.read(1)
        if byte == b"\n":
            if line.strip() == expected:
                return
            line.clear()
        elif byte and len(line) < 128:
            line.extend(byte)
    raise TimeoutError("No LED confirmation. Check the COM port and upload the current Arduino sketch.")


def main(*, fixed_state=None):
    description = __doc__ if fixed_state is None else "Disable night vision by turning off the onboard infrared LEDs."
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--port", required=True, help="Camera serial port, for example COM5")
    if fixed_state is None:
        parser.add_argument("state", choices=("on", "off"), help="Set the infrared LEDs on or off")
    else:
        parser.set_defaults(state=fixed_state)
    args = parser.parse_args()

    try:
        import serial
    except ImportError:
        parser.exit(1, "Install dependencies with: python -m pip install -r requirements.txt\n")

    try:
        with open_camera_port(serial, args.port) as port:
            set_infrared_leds(port, enabled=args.state == "on")
    except (OSError, RuntimeError) as error:
        parser.exit(1, f"LED control failed: {error}\n")

    print(f"Camera confirmed infrared LEDs {args.state}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
