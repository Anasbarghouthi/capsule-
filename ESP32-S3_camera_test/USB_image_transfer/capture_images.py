"""Request color JPEGs from a DFR1154 and save them in the configured Data folder."""

import argparse
from array import array
from contextlib import contextmanager
from datetime import datetime
from io import BytesIO
from pathlib import Path
import time
import sys


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from project_data_paths import image_path
IMAGE_DIR = image_path("ESP32-S3_camera_test/images")
BAUD_RATE = 115200  # USB CDC port setting, not the native USB wire speed.
CAPTURE_TIMEOUT = 20.0
MAX_FRAME_BYTES = 2_000_000
MAX_HEADER_BYTES = 160
USB_BLOCK_SIZE = 1024
USB_BLOCK_TIMEOUT = 2.0


@contextmanager
def open_camera_port(serial, port_name):
    """Open the USB serial connection and discard startup bytes."""
    with serial.Serial(baudrate=BAUD_RATE, timeout=0.2, write_timeout=2) as port:
        port.port = port_name
        port.rts = False
        port.open()
        time.sleep(2)
        port.reset_input_buffer()
        yield port


def read_header(port, deadline):
    """Read a camera reply, allowing for unrelated startup text on the port."""
    line = bytearray()
    while time.monotonic() < deadline:
        char = port.read(1)
        if char == b"\n":
            header = bytes(line).strip()
            line.clear()
            if header.startswith(b"CAMERR "):
                message = header[7:].decode("ascii", errors="replace")
                if message == "Could not encode a JPEG.":
                    message += " This is the older firmware. Reopen and upload the current sketch."
                raise RuntimeError(message)
            kind, _, payload = header.partition(b" ")
            if kind in (b"CAMJPEG", b"CAMJPEG_BLOCK"):
                size = payload
                if not size.isdigit() or not 4 <= int(size) <= MAX_FRAME_BYTES:
                    raise RuntimeError("The camera sent an invalid JPEG length.")
                return int(size), None, kind.endswith(b"_BLOCK")
            if kind in (b"CAMRGB565", b"CAMRGB565_BLOCK"):
                fields = payload.split()
                if len(fields) != 3 or not all(field.isdigit() for field in fields):
                    raise RuntimeError("The camera sent an invalid RGB565 header.")
                width, height, size = map(int, fields)
                if not width or not height or size != width * height * 2 or size > MAX_FRAME_BYTES:
                    raise RuntimeError("The camera sent invalid RGB565 dimensions.")
                return size, (width, height), kind.endswith(b"_BLOCK")
        elif char and len(line) < MAX_HEADER_BYTES:
            line.extend(char)
    raise TimeoutError("No reply from the camera. Check the port and uploaded sketch.")


def rgb565_to_jpeg(frame, dimensions):
    """Expand the camera's big-endian RGB565 pixels and encode them on the laptop."""
    from PIL import Image

    # Pillow's packed 5-6-5 decoder expects little-endian bytes.
    packed = array("H")
    packed.frombytes(frame)
    packed.byteswap()
    image = Image.frombytes("RGB", dimensions, packed.tobytes(), "raw", "BGR;16")
    output = BytesIO()
    image.save(output, format="JPEG", quality=90, subsampling=0)
    return output.getvalue()


def capture_jpeg(port, night_vision=False):
    """Request one photo and return its complete JPEG byte sequence."""
    if port.write(b"N" if night_vision else b"C") != 1:
        raise RuntimeError("Could not send the capture command.")
    deadline = time.monotonic() + CAPTURE_TIMEOUT
    size, dimensions, block_mode = read_header(port, deadline)
    image = bytearray()
    while len(image) < size:
        end = size
        if block_mode:
            if port.write(b"B") != 1:
                raise RuntimeError("Could not request the next USB block.")
            end = min(len(image) + USB_BLOCK_SIZE, size)
            deadline = time.monotonic() + USB_BLOCK_TIMEOUT
        while len(image) < end and time.monotonic() < deadline:
            image.extend(port.read(min(4096, end - len(image))))
        if len(image) != end:
            raise TimeoutError(f"Received only {len(image)} of {size} frame bytes.")

    if dimensions is not None:
        return rgb565_to_jpeg(image, dimensions)
    if not image.startswith(b"\xff\xd8") or not image.endswith(b"\xff\xd9"):
        raise RuntimeError("The received frame is missing JPEG boundary markers.")
    return bytes(image)


def save_jpeg(image, night_vision=False):
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    prefix = "capture_ir" if night_vision else "capture"
    path = IMAGE_DIR / f"{prefix}_{timestamp}.jpg"
    with path.open("xb") as output:
        output.write(image)
    return path


def main(*, default_night_vision=False):
    description = "Capture night-vision photos over USB." if default_night_vision else __doc__
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--port", help="Camera serial port, for example COM5 on Windows")
    parser.add_argument("--count", type=int, default=1, help="Number of photos to take")
    if not default_night_vision:
        parser.add_argument("--night-vision", action="store_true", help="Use the onboard IR LEDs for each photo")
    parser.set_defaults(night_vision=default_night_vision)
    parser.add_argument("--list-ports", action="store_true", help="Show available serial ports")
    args = parser.parse_args()
    if args.count < 1:
        parser.error("--count must be at least 1")
    if not args.list_ports and not args.port:
        parser.error("use --port COM5, or run --list-ports to find the camera")

    try:
        import serial
        from serial.tools import list_ports
        from PIL import Image
    except ImportError:
        parser.exit(1, "Install dependencies with: python -m pip install -r requirements.txt\n")

    if args.list_ports:
        ports = sorted(list_ports.comports())
        for info in ports:
            print(f"{info.device}  {info.description}")
        if not ports:
            print("No serial ports detected.")
        return 0

    try:
        with open_camera_port(serial, args.port) as port:
            for _ in range(args.count):
                started = time.perf_counter()
                image = capture_jpeg(port, night_vision=args.night_vision)
                path = save_jpeg(image, night_vision=args.night_vision)
                elapsed = time.perf_counter() - started
                with Image.open(BytesIO(image)) as preview:
                    width, height = preview.size
                print(f"Saved {path.name} | {width} x {height} | {len(image):,} bytes | {elapsed:.2f} s")
    except (OSError, RuntimeError) as error:
        parser.exit(1, f"Capture failed: {error}\n")
    except KeyboardInterrupt:
        parser.exit(130, f"Capture stopped. Completed images are in {IMAGE_DIR}.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
