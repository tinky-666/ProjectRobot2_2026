from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from firmware.k210_main import FaceFrames, face_symbol
from hash_sample import file_digest


class CameraOptionsTests(unittest.TestCase):
    def test_k210_remaps_three_ids_and_unknown(self):
        for module_id, digit in [(b"00", "1"), (b"01", "2"), (b"02", "3")]:
            self.assertEqual(face_symbol(b"$08Y" + module_id), digit)
        self.assertEqual(face_symbol(b"$08N"), "?")
        self.assertEqual(face_symbol(b"$08Y99"), "?")
        self.assertIsNone(face_symbol(b"$14Y01"))

    def test_k210_frame_resynchronization(self):
        parser = FaceFrames()
        self.assertEqual(parser.feed(b"noise$08Y0"), [])
        self.assertEqual(parser.feed(b"1#$08N#"), ["2", "?"])
        self.assertEqual(parser.feed(b"$99" + b"a" * 42 + b"#$08Y02#"), ["3"])

    def test_exported_sample_digest(self):
        with TemporaryDirectory() as location:
            sample = Path(location) / "synthetic-test.bin"
            sample.write_bytes(b"abc")
            expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
            self.assertEqual(file_digest(sample), expected)
            sample.write_bytes(b"abcd")
            self.assertNotEqual(file_digest(sample), expected)
