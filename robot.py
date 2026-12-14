"""Classroom face identification and USB micro:bit display."""

import argparse
from contextlib import ExitStack
import hashlib
import importlib
import os
from pathlib import Path
import sys
import time
from urllib.request import ProxyHandler, build_opener

LOCAL = Path(__file__).resolve().parent / "private"
MODEL = LOCAL / "faces.yml"
DIGESTS = LOCAL / "face_hashes.txt"
LIMIT = 55.0


def digest(data):
    return hashlib.sha256(data).hexdigest()


def symbol_for(count, label, distance, limit=LIMIT):
    if count == 0:
        return "0"
    if count == 1 and label in (1, 2, 3) and distance <= limit:
        return str(label)
    return "?"


def require(module):
    try:
        return importlib.import_module(module)
    except ImportError as error:
        raise RuntimeError(f"Missing {module}. Run the setup in START_HERE.md.") from error


def command(connection, message):
    expected = "PONG" if message == "PING" else "OK " + message
    connection.write((message + "\n").encode("ascii"))
    answer = connection.readline().decode("ascii", errors="replace").strip()
    if answer != expected:
        raise RuntimeError(f"Expected {expected!r}, got {answer!r}. Check firmware and COM port.")
    return answer


def connect(port):
    serial = require("serial")
    return serial.Serial(port, baudrate=115200, timeout=2, write_timeout=2)


def display_test(port):
    with connect(port) as connection:
        print(command(connection, "PING"))
        for symbol in "123?0":
            print(command(connection, symbol), flush=True)
            time.sleep(0.65)


def open_vision():
    cv = require("cv2")
    if not hasattr(cv, "face"):
        raise RuntimeError("Install opencv-contrib-python in the project environment.")
    cascade = Path(cv.data.haarcascades) / "haarcascade_frontalface_default.xml"
    # OpenCV's Windows file APIs can fail on non-ASCII paths.
    storage = cv.FileStorage(cascade.read_text(encoding="utf-8"), cv.FILE_STORAGE_READ | cv.FILE_STORAGE_MEMORY)
    detector = cv.CascadeClassifier()
    try:
        loaded = storage.isOpened() and detector.read(storage.getFirstTopLevelNode())
    finally:
        storage.release()
    if not loaded or detector.empty():
        raise RuntimeError("OpenCV face detector could not load.")
    return cv, detector


def face_crops(cv, detector, frame):
    gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
    boxes = detector.detectMultiScale(gray, 1.15, 5, minSize=(65, 65))
    faces = [
        cv.equalizeHist(cv.resize(gray[y:y+h, x:x+w], (120, 120)))
        for x, y, w, h in boxes
    ]
    for x, y, w, h in boxes:
        cv.rectangle(frame, (x, y), (x + w, y + h), (0, 210, 0), 2)
    return faces


def enroll_sample(key, faces, samples, labels, model):
    if key in b"123":
        label = key - ord("0")
        if len(faces) != 1:
            print("Capture skipped: exactly one visible face is required.")
        elif labels.count(label) < 30:
            samples.append(faces[0])
            labels.append(label)
    if key != ord("s"):
        return False
    if any(labels.count(label) < 10 for label in (1, 2, 3)):
        print("Capture at least 10 samples per person before saving.")
        return False
    model.train(samples, require("numpy").array(labels, dtype="int32"))
    LOCAL.mkdir(exist_ok=True)
    pending = MODEL.with_name("faces.pending.yml")
    model.write(os.path.relpath(pending))
    pending.replace(MODEL)
    print(f"Saved {MODEL}.")
    return True


def reset_display(connection):
    try:
        command(connection, "0")
    except (OSError, RuntimeError) as error:
        print(f"Could not reset LED: {error}", file=sys.stderr)


def open_camera(cv, args, resources):
    if args.stream is None:
        camera = cv.VideoCapture(args.camera)
        unavailable = "Camera unavailable. Try --camera 1 or close other camera apps."
    else:
        camera = cv.VideoCapture(args.stream, cv.CAP_FFMPEG, [
            cv.CAP_PROP_OPEN_TIMEOUT_MSEC, 4000,
            cv.CAP_PROP_READ_TIMEOUT_MSEC, 4000,
        ])
        unavailable = "Stream unavailable. Verify the camera Wi-Fi and URL in a browser."
    resources.callback(camera.release)
    if not camera.isOpened():
        raise RuntimeError(unavailable)
    return camera


def camera_check(args):
    cv = require("cv2")
    with ExitStack() as resources:
        camera = open_camera(cv, args, resources)
        ok, frame = camera.read()
        if not ok or frame is None or not frame.size:
            raise RuntimeError("No frame received. Check the selected camera source.")
        height, width = frame.shape[:2]
        print(f"Camera frame received: {width} x {height}")


def probe_stream(url):
    if not url.startswith(("http://", "https://")):
        raise RuntimeError("Use an HTTP or HTTPS camera stream URL.")
    opener = build_opener(ProxyHandler({}))
    with opener.open(url, timeout=4) as response:
        content_type = response.headers.get_content_type()
        if content_type not in ("multipart/x-mixed-replace", "image/jpeg"):
            raise RuntimeError(f"Unexpected response type: {content_type}. Check the stream URL.")
        data = bytearray()
        start = -1
        deadline = time.monotonic() + 4
        while len(data) < 1024 * 1024 and time.monotonic() < deadline:
            chunk = response.read1(8192)
            if not chunk:
                break
            previous_end = max(0, len(data) - 1)
            data.extend(chunk)
            if start == -1:
                start = data.find(b"\xff\xd8", previous_end)
            if start != -1 and data.find(b"\xff\xd9", max(start + 2, previous_end)) != -1:
                print(f"JPEG image received ({content_type}).")
                return
    raise RuntimeError("No complete JPEG received. Check the camera preview in a browser.")


def vision(args):
    cv, detector = open_vision()
    model = cv.face.LBPHFaceRecognizer_create()
    enrolling = args.action == "enroll"
    if not enrolling:
        if not MODEL.is_file():
            raise RuntimeError("Run the enroll command before live recognition.")
        model.read(os.path.relpath(MODEL))

    with ExitStack() as resources:
        resources.callback(cv.destroyAllWindows)
        connection = resources.enter_context(connect(args.port)) if args.port else None
        if connection:
            command(connection, "PING")
            resources.callback(reset_display, connection)
            command(connection, "0")
        camera = open_camera(cv, args, resources)
        samples, labels = [], []
        last_symbol = None
        last_digest_time = float("-inf")
        while True:
            ok, frame = camera.read()
            if not ok:
                raise RuntimeError("Camera stopped delivering frames.")
            faces = face_crops(cv, detector, frame)
            if enrolling:
                counts = " ".join(f"{label}={labels.count(label)}" for label in (1, 2, 3))
                message = f"1/2/3 capture | S save | Q quit | {counts}"
            else:
                label, distance = model.predict(faces[0]) if len(faces) == 1 else (None, None)
                symbol = symbol_for(len(faces), label, distance, args.threshold)
                if symbol != last_symbol:
                    if connection:
                        command(connection, symbol)
                    print(f"LED={symbol} distance={distance}", flush=True)
                    last_symbol = symbol
                now = time.monotonic()
                if symbol in "123" and now - last_digest_time >= 3:
                    value = digest(faces[0].tobytes())
                    with DIGESTS.open("a", encoding="ascii") as output:
                        output.write(value + "\n")
                    print(f"SHA-256={value}", flush=True)
                    last_digest_time = now
                message = f"LED {symbol}" if distance is None else f"LED {symbol} | Distance {distance:.1f}"
            cv.putText(frame, message, (12, 26), cv.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
            cv.imshow("ProjectRobot2", frame)
            key = cv.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                return
            if enrolling and enroll_sample(key, faces, samples, labels, model):
                return


def add_camera_source(parser):
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--camera", type=int, default=0, help="Local camera index (default: 0)")
    source.add_argument("--stream", help="Verified HTTP camera stream URL")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("ports", help="List serial COM ports")
    led = sub.add_parser("led-test", help="Verify firmware and display")
    led.add_argument("--port", required=True)
    check = sub.add_parser("camera-check", help="Read one frame without saving it")
    add_camera_source(check)
    probe = sub.add_parser("stream-probe", help="Check HTTP JPEG delivery without OpenCV")
    probe.add_argument("url")
    enroll = sub.add_parser("enroll", help="Enroll three agreed participants")
    enroll.set_defaults(port=None)
    add_camera_source(enroll)
    run = sub.add_parser("run", help="Run live recognition")
    add_camera_source(run)
    run.add_argument("--threshold", type=float, default=LIMIT)
    display = run.add_mutually_exclusive_group(required=True)
    display.add_argument("--port")
    display.add_argument("--screen-only", action="store_true")
    args = parser.parse_args()
    if args.action == "ports":
        ports = require("serial.tools.list_ports").comports()
        for port in sorted(ports):
            print(f"{port.device}: {port.description}")
        if not ports:
            print("No serial ports detected.")
    elif args.action == "led-test":
        display_test(args.port)
    elif args.action == "camera-check":
        camera_check(args)
    elif args.action == "stream-probe":
        probe_stream(args.url)
    else:
        if args.action == "run" and not 0 < args.threshold < float("inf"):
            parser.error("--threshold must be finite and positive")
        # Keep the ASCII model filename relative to the project, even on a Unicode path.
        os.chdir(Path(__file__).resolve().parent)
        vision(args)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError) as error:
        sys.exit(f"Error: {error}")
