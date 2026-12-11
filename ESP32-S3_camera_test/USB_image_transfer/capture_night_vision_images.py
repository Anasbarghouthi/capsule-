"""Capture images using the DFR1154's built-in infrared LEDs."""

if __package__:
    from .capture_images import main
else:
    from capture_images import main


if __name__ == "__main__":
    raise SystemExit(main(default_night_vision=True))
