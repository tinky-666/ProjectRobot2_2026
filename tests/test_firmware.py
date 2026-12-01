import runpy
import sys
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch


class EndOfSimulation(Exception):
    pass


class FirmwareTests(unittest.TestCase):
    def test_fragmented_usb_commands(self):
        received = iter([b"PI", b"NG\r\n1\n", b"2\n3\n?\n0\nbroken\n"])
        output = []
        shown = []

        def read():
            try:
                return next(received)
            except StopIteration:
                raise EndOfSimulation from None

        fake_microbit = SimpleNamespace(
            button_a=SimpleNamespace(was_pressed=lambda: False),
            display=SimpleNamespace(show=shown.append),
            sleep=lambda duration: None,
            uart=SimpleNamespace(init=lambda **options: None, read=read, write=output.append),
        )
        script = Path(__file__).resolve().parents[1] / "firmware" / "main.py"
        with patch.dict(sys.modules, {"microbit": fake_microbit}):
            with self.assertRaises(EndOfSimulation):
                runpy.run_path(str(script))

        self.assertEqual(output, [b"PONG\n", b"OK 1\n", b"OK 2\n", b"OK 3\n", b"OK ?\n", b"OK 0\n", b"ERR\n"])
        self.assertEqual(shown, ["0", "1", "2", "3", "?", "0"])
