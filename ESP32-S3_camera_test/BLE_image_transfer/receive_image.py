"""Receive one verified RGB565 image from the DFR1154 BLE test firmware."""
from __future__ import annotations

import argparse
import asyncio
import io
import struct
import sys
import time
import zlib
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from project_data_paths import image_path

SERVICE = "6c7b1000-4c39-4c5a-a80a-417d9770b2a1"
CONTROL = "6c7b1001-4c39-4c5a-a80a-417d9770b2a1"
STATUS = "6c7b1002-4c39-4c5a-a80a-417d9770b2a1"
DATA = "6c7b1003-4c39-4c5a-a80a-417d9770b2a1"
STATUS_FORMAT = struct.Struct("<BBHHII")
MAX_BYTES = 320 * 240 * 2
CHUNK_SIZE = 16
OUTPUT = image_path("ESP32-S3_camera_test/BLE_image_transfer/images")


def parse_status(payload: bytes) -> tuple[int, int, int, int]:
    if len(payload) != STATUS_FORMAT.size:
        raise ValueError("Invalid camera status length.")
    state, fmt, width, height, length, checksum = STATUS_FORMAT.unpack(payload)
    if state == 3:
        raise RuntimeError("The camera could not capture an RGB565 frame.")
    if state in (0, 1):
        return state, 0, 0, 0
    if state != 2 or fmt != 1 or not width or not height:
        raise ValueError("Unexpected camera status or frame format.")
    if length != width * height * 2 or length > MAX_BYTES:
        raise ValueError("Invalid frame dimensions or length.")
    return state, width, height, checksum


async def receive_frame(client, *, chunk_timeout: float = 5.0):
    """Download a frame using acknowledged offset requests and validate CRC32."""
    await asyncio.wait_for(client.write_gatt_char(CONTROL, b"C", response=True), chunk_timeout)
    deadline = time.monotonic() + 20.0
    while True:
        raw_status = bytes(await asyncio.wait_for(client.read_gatt_char(STATUS), chunk_timeout))
        state, width, height, expected_crc = parse_status(raw_status)
        if state == 2:
            break
        if time.monotonic() >= deadline:
            raise TimeoutError("Camera did not complete capture within 20 seconds.")
        await asyncio.sleep(0.1)
    total = width * height * 2
    frame = bytearray()
    while len(frame) < total:
        offset = len(frame)
        request = b"R" + struct.pack("<I", offset)
        await asyncio.wait_for(client.write_gatt_char(CONTROL, request, response=True), chunk_timeout)
        chunk_deadline = time.monotonic() + chunk_timeout
        while True:
            packet = bytes(await asyncio.wait_for(client.read_gatt_char(DATA), chunk_timeout))
            if len(packet) >= 4 and struct.unpack_from("<I", packet)[0] == offset:
                chunk = packet[4:]
                expected_length = min(CHUNK_SIZE, total - offset)
                if len(chunk) != expected_length:
                    raise ValueError(f"Invalid data length at offset {offset}.")
                frame.extend(chunk)
                break
            if time.monotonic() >= chunk_deadline:
                raise TimeoutError(f"No matching camera data at offset {offset}.")
            await asyncio.sleep(0.01)
        if len(frame) % 4096 == 0 or len(frame) == total:
            print(f"Received {len(frame):,} / {total:,} bytes", flush=True)
    actual_crc = zlib.crc32(frame) & 0xffffffff
    if actual_crc != expected_crc:
        raise ValueError(f"Image checksum mismatch: expected {expected_crc:08x}, received {actual_crc:08x}.")
    return bytes(frame), width, height


def save_frame(frame: bytes, width: int, height: int, output: Path) -> Path:
    from PIL import Image

    # Match the existing USB receiver: sensor bytes are big-endian RGB565.
    swapped = bytearray(len(frame))
    swapped[0::2], swapped[1::2] = frame[1::2], frame[0::2]
    image = Image.frombytes("RGB", (width, height), bytes(swapped), "raw", "BGR;16")
    encoded = io.BytesIO()
    image.save(encoded, format="PNG")
    output.mkdir(parents=True, exist_ok=True)
    path = output / f"ble_capture_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.png"
    with path.open("xb") as file:
        file.write(encoded.getvalue())
    return path


async def main(args):
    try:
        from bleak import BleakClient, BleakScanner
    except ImportError as exc:
        raise RuntimeError("Install dependencies: python -m pip install -r requirements.txt") from exc
    print("Scanning for CapsuleCamera...", flush=True)
    discovered = await BleakScanner.discover(timeout=args.scan_seconds, return_adv=True)
    candidates = [(device, adv) for device, adv in discovered.values()
                  if SERVICE in [uuid.lower() for uuid in (adv.service_uuids or [])]]
    if args.address:
        candidates = [(device, adv) for device, adv in candidates
                      if device.address.casefold() == args.address.casefold()]
    if not candidates:
        raise RuntimeError("No matching BLE camera found. Check power, firmware and Bluetooth.")
    for device, _ in candidates:
        print(f"Found: {device.name or 'BLE camera'} ({device.address})")
    if args.scan:
        return
    if len(candidates) != 1:
        raise RuntimeError("More than one camera found; repeat with --address ADDRESS.")
    async with BleakClient(candidates[0][0], timeout=20.0) as client:
        frame, width, height = await asyncio.wait_for(receive_frame(client), timeout=args.timeout)
    path = save_frame(frame, width, height, args.output)
    print(f"Saved verified {width}x{height} image: {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scan", action="store_true", help="List cameras without capturing.")
    parser.add_argument("--address", help="Choose a camera if more than one is found.")
    parser.add_argument("--scan-seconds", type=float, default=8.0)
    parser.add_argument("--timeout", type=float, default=600.0, help="Total transfer timeout in seconds.")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if args.scan_seconds <= 0 or args.timeout <= 0:
        parser.error("Timeouts must be positive.")
    try:
        asyncio.run(main(args))
    except (Exception, KeyboardInterrupt) as error:
        print(f"BLE transfer failed: {error or 'interrupted'}", file=sys.stderr)
        raise SystemExit(1)
