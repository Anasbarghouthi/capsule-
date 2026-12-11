"""Offline USB capture and infrared command tests."""
import io
import tempfile
import unittest
from pathlib import Path

from PIL import Image
import capture_images as camera
from control_infrared_leds import set_infrared_leds


class FakePort:
    def __init__(self, data):
        self.data = bytearray(data)
        self.writes = []

    def read(self, count):
        result = bytes(self.data[:count])
        del self.data[:count]
        return result

    def write(self, data):
        self.writes.append(bytes(data))
        return len(data)


class UsbTransferTests(unittest.TestCase):
    def setUp(self):
        buffer = io.BytesIO()
        Image.new("RGB", (4, 3), (90, 30, 10)).save(buffer, format="JPEG")
        self.jpeg = buffer.getvalue()

    def test_normal_and_infrared_capture(self):
        for night, command in ((False, b"C"), (True, b"N")):
            with self.subTest(night=night):
                port = FakePort(f"CAMJPEG_BLOCK {len(self.jpeg)}\n".encode() + self.jpeg)
                self.assertEqual(camera.capture_jpeg(port, night_vision=night), self.jpeg)
                self.assertEqual(port.writes, [command, b"B"])

    def test_invalid_frame_rejected(self):
        port = FakePort(b"CAMJPEG_BLOCK 4\nABCD")
        with self.assertRaisesRegex(RuntimeError, "boundary"):
            camera.capture_jpeg(port)

    def test_infrared_commands(self):
        for enabled, reply, command in ((True, b"CAMIR ON\n", b"I"),
                                        (False, b"CAMIR OFF\n", b"O")):
            with self.subTest(enabled=enabled):
                port = FakePort(reply)
                set_infrared_leds(port, enabled)
                self.assertEqual(port.writes, [command])

    def test_save_jpeg_in_configured_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            previous = camera.IMAGE_DIR
            try:
                camera.IMAGE_DIR = Path(temp)
                normal = camera.save_jpeg(self.jpeg)
                infrared = camera.save_jpeg(self.jpeg, night_vision=True)
                self.assertTrue(normal.name.startswith("capture_"))
                self.assertTrue(infrared.name.startswith("capture_ir_"))
                self.assertEqual(normal.read_bytes(), self.jpeg)
                self.assertEqual(infrared.read_bytes(), self.jpeg)
            finally:
                camera.IMAGE_DIR = previous


if __name__ == "__main__":
    unittest.main()
