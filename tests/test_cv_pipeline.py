import io
from contextlib import redirect_stdout
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import robot


@unittest.skipUnless(find_spec("cv2") and find_spec("numpy"), "Install the optional vision dependencies")
class VisionPipelineTests(unittest.TestCase):
    def test_model_round_trip_and_display_with_synthetic_crops(self):
        cv, _detector = robot.open_vision()
        np = robot.require("numpy")
        generator = np.random.default_rng(400)
        images = generator.integers(0, 256, (4, 120, 120), dtype=np.uint8)
        labels = [1] * 10 + [2] * 10 + [3] * 10
        samples = [images[label - 1] for label in labels]
        model = cv.face.LBPHFaceRecognizer_create()

        # ASCII temporary names exercise the same relative I/O used from a Unicode project path.
        with TemporaryDirectory(dir=".") as directory:
            local = Path(directory).resolve() / "private"
            frame = np.zeros((120, 120, 3), dtype=np.uint8)
            camera = Mock()
            camera.read.return_value = (True, frame)
            connection = Mock()
            connection.readline.side_effect = [
                b"PONG\n", b"OK 0\n", b"OK 1\n", b"OK 2\n", b"OK 3\n",
                b"OK ?\n", b"OK 0\n", b"OK ?\n", b"OK 0\n",
            ]
            args = SimpleNamespace(action="run", port="COM-test", threshold=55.0)
            with (
                patch.multiple(robot, LOCAL=local, MODEL=local / "faces.yml", DIGESTS=local / "face_hashes.txt"),
                patch.object(robot, "open_camera", return_value=camera),
                patch.object(robot, "connect") as connect,
                patch.object(robot, "face_crops", side_effect=[
                    [images[0]], [images[1]], [images[2]], [images[3]], [], [images[0], images[1]],
                ]),
                patch.object(robot.time, "monotonic", side_effect=[0, 4, 8, 12, 16, 20]),
                patch.object(cv, "imshow"),
                patch.object(cv, "waitKey", side_effect=[0, 0, 0, 0, 0, ord("q")]),
                patch.object(cv, "destroyAllWindows"),
                redirect_stdout(io.StringIO()),
            ):
                connect.return_value.__enter__.return_value = connection
                self.assertTrue(robot.enroll_sample(ord("s"), [], samples, labels, model))
                robot.vision(args)
                self.assertEqual(robot.DIGESTS.read_text(encoding="ascii").splitlines(), [
                    robot.digest(image.tobytes()) for image in images[:3]
                ])

            self.assertEqual([call.args[0] for call in connection.write.call_args_list], [
                b"PING\n", b"0\n", b"1\n", b"2\n", b"3\n", b"?\n", b"0\n", b"?\n", b"0\n",
            ])
