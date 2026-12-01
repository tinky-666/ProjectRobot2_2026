import unittest
from pathlib import Path

from robot import command, digest, symbol_for


class SerialStub:
    def __init__(self, response):
        self.response = response

    def write(self, data):
        self.written = data

    def readline(self):
        return self.response


class ProjectTests(unittest.TestCase):
    def test_registered_numbers(self):
        for label in (1, 2, 3):
            self.assertEqual(symbol_for(1, label, 45), str(label))

    def test_no_face_unknown_and_multiple_faces(self):
        self.assertEqual(symbol_for(0, None, None), "0")
        self.assertEqual(symbol_for(1, 1, 60), "?")
        self.assertEqual(symbol_for(1, 9, 10), "?")
        self.assertEqual(symbol_for(2, None, None), "?")

    def test_cutoff(self):
        self.assertEqual(symbol_for(1, 2, 55), "2")
        self.assertEqual(symbol_for(1, 2, 55.1), "?")

    def test_hash(self):
        self.assertEqual(digest(b"abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertNotEqual(digest(b"abc"), digest(b"abd"))

    def test_protocol(self):
        stub = SerialStub(b"OK 2\n")
        self.assertEqual(command(stub, "2"), "OK 2")
        self.assertEqual(stub.written, b"2\n")
        self.assertEqual(command(SerialStub(b"PONG\n"), "PING"), "PONG")

    def test_bad_ack(self):
        for response in (b"", b"OK 3\n"):
            with self.assertRaisesRegex(RuntimeError, "firmware and COM port"):
                command(SerialStub(response), "2")

    def test_firmware_syntax(self):
        path = Path(__file__).resolve().parents[1] / "firmware" / "main.py"
        compile(path.read_bytes(), str(path), "exec")
