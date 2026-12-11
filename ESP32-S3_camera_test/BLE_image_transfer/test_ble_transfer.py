"""Offline tests for the BLE image protocol; no camera or Bluetooth needed."""
import contextlib
import io
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from PIL import Image
from receive_image import CONTROL, DATA, STATUS, STATUS_FORMAT, receive_frame, save_frame


class FakeCamera:
    def __init__(self, frame, width, height, *, bad_crc=False):
        self.frame = frame
        self.width = width
        self.height = height
        self.crc = zlib.crc32(frame) ^ (1 if bad_crc else 0)
        self.offset = 0
        self.first_chunk_read = False
        self.requests = []

    async def write_gatt_char(self, uuid, data, response=False):
        assert uuid == CONTROL and response
        self.requests.append(bytes(data))
        if data[:1] == b"R":
            self.offset = struct.unpack("<I", data[1:])[0]
            self.first_chunk_read = True

    async def read_gatt_char(self, uuid):
        if uuid == STATUS:
            return STATUS_FORMAT.pack(2, 1, self.width, self.height, len(self.frame), self.crc)
        assert uuid == DATA
        if self.first_chunk_read:
            self.first_chunk_read = False
            return b"\xff\xff\xff\xff"
        return struct.pack("<I", self.offset) + self.frame[self.offset:self.offset + 16]


class TransferTests(unittest.IsolatedAsyncioTestCase):
    async def test_receive_reassembles_and_saves_verified_image(self):
        frame = bytes(range(20))
        client = FakeCamera(frame, 5, 2)
        with contextlib.redirect_stdout(io.StringIO()):
            result, width, height = await receive_frame(client)
        self.assertEqual(result, frame)
        self.assertEqual((width, height), (5, 2))
        self.assertEqual(client.requests, [b"C", b"R" + struct.pack("<I", 0), b"R" + struct.pack("<I", 16)])
        with tempfile.TemporaryDirectory() as temp:
            saved = save_frame(result, width, height, Path(temp))
            self.assertTrue(saved.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    async def test_corrupted_frame_is_rejected(self):
        client = FakeCamera(bytes(range(20)), 5, 2, bad_crc=True)
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                await receive_frame(client)

    async def test_invalid_dimensions_are_rejected(self):
        client = FakeCamera(bytes(range(20)), 7, 2)
        with self.assertRaisesRegex(ValueError, "dimensions"):
            await receive_frame(client)

    async def test_missing_chunk_times_out(self):
        class StaleCamera(FakeCamera):
            async def read_gatt_char(self, uuid):
                if uuid == DATA:
                    return b"\xff\xff\xff\xff"
                return await super().read_gatt_char(uuid)

        client = StaleCamera(bytes(range(20)), 5, 2)
        with self.assertRaisesRegex(TimeoutError, "offset"):
            await receive_frame(client, chunk_timeout=0.03)

    async def test_rgb565_primary_colors(self):
        with tempfile.TemporaryDirectory() as temp:
            saved = save_frame(bytes.fromhex("f80007e0001f"), 3, 1, Path(temp))
            with Image.open(saved) as image:
                self.assertEqual(list(image.getdata()), [(255, 0, 0), (0, 255, 0), (0, 0, 255)])


if __name__ == "__main__":
    unittest.main()
