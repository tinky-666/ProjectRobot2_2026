from pathlib import Path
from contextlib import ExitStack
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from firmware.k210_main import FaceFrames, face_symbol
from hash_sample import file_digest
from robot import open_camera


class CameraOptionsTests(unittest.TestCase):
    def test_local_camera_uses_the_selected_index_and_releases_it(self):
        cv = Mock()
        with ExitStack() as resources:
            camera = open_camera(cv, SimpleNamespace(camera=1, stream=None), resources)
            cv.VideoCapture.assert_called_once_with(1)
        camera.release.assert_called_once()

    def test_stream_open_passes_timeouts_and_releases_unavailable_capture(self):
        cv = Mock(CAP_FFMPEG=1900, CAP_PROP_OPEN_TIMEOUT_MSEC=53, CAP_PROP_READ_TIMEOUT_MSEC=54)
        camera = cv.VideoCapture.return_value
        camera.isOpened.return_value = False
        stream = "http://192.168.4.1:81/stream"
        with self.assertRaisesRegex(RuntimeError, "Stream unavailable"), ExitStack() as resources:
            open_camera(cv, SimpleNamespace(stream=stream), resources)
        cv.VideoCapture.assert_called_once_with(stream, 1900, [53, 4000, 54, 4000])
        camera.release.assert_called_once()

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
