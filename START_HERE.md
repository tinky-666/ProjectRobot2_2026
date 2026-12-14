# Windows bring-up

## Run from the prepared project folder

The prepared Windows x64 folder has a project-local Python 3.12 and the pinned dependencies in `offline/python/`. Open PowerShell in the project root and run these checks before connecting the board.

~~~powershell
$robotPython = '.\offline\python\python.exe'
& $robotPython -B -m unittest discover -s tests -v
& $robotPython robot.py ports
~~~

Use `offline/ProjectRobot2_USB_LED.hex` for the USB LED route. `offline/ProjectRobot2_K210_LED.hex` is for the micro:bit receiver when the kit and UART interface match `HARDWARE_OPTIONS.md`. Follow the course sample first to identify the original camera output. The Chinese lab checklist in `submission/` lists the commands for the prepared Python path.

## 1. Prepare before the lab

For a fresh checkout, use stable 64-bit Python 3.12 on Windows. Check that the launcher reports it with `py -3.12 --version`. The standalone board program needs no camera or host libraries.

Open PowerShell in this project directory. The setup script creates a project-local virtual environment and leaves system Python untouched.

~~~powershell
.\setup.ps1
~~~

If scripts are blocked by the current PowerShell policy, use the equivalent commands at the prompt.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -c "import cv2,numpy,serial; assert hasattr(cv2,'face'); print('Dependencies OK')"
~~~

If Python 3.12 is installed without the launcher, find its executable and pass the full file path with `-PythonExe` to setup.ps1, or run that executable with `-m venv .venv` manually. Keep wheels for the same Python version and Windows architecture if installing offline.

~~~powershell
py -3.12 -m pip download --only-binary=:all: -r requirements.txt -d wheels
.\setup.ps1 -WheelDirectory .\wheels
~~~

- [Python for Windows](https://www.python.org/downloads/windows/)
- [micro:bit Python Editor](https://python.microbit.org/)
- [Official flashing instructions](https://support.microbit.org/support/solutions/articles/19000135210-python-editor-guide)
- [micro:bit MicroPython UART](https://microbit-micropython.readthedocs.io/en/v2-docs/uart.html)

## 2. Verify the board before fitting it to the car

1. Connect just the micro:bit to the Windows computer with a USB data cable.
2. Drag `offline/ProjectRobot2_USB_LED.hex` to the MICROBIT drive. If the prepared HEX is unavailable, open the Python Editor, replace the program with `firmware/main.py`, and save the HEX or send the program to the board.
3. Expect the LED to show 0 after boot. Press button A once and verify 1, 2, 3, then 0. Record the sequence.
4. Close the editor's serial console. Run the commands below and replace COM5 with the actual port reported by Windows. If more than one port appears, compare the output with the board unplugged and plugged in.

~~~powershell
.\.venv\Scripts\python.exe robot.py ports
.\.venv\Scripts\python.exe robot.py led-test --port COM5
~~~

Expected terminal lines: PONG, OK 1, OK 2, OK 3, OK ?, OK 0. Check that the LED matches the replies. If the port cannot open, close the serial console or another terminal and retry. If the handshake times out, check the port and reflash the supplied firmware.

Fit the board to the car only after confirming the exact board, camera, expansion board and power requirements with the course instructions. This USB firmware does not control the motors or access the car camera.

## 3. Validate the computer-assisted camera route

Use this route if the course allows the computer to do the recognition. Use a Windows-visible webcam, with the computer's built-in webcam as a bench option if needed. A vendor module reporting only learned IDs requires a different adapter. First verify whether that module can expose captured pixels or another approved input for the hash requirement.

~~~powershell
.\.venv\Scripts\python.exe robot.py enroll --camera 0
.\.venv\Scripts\python.exe robot.py run --camera 0 --screen-only
.\.venv\Scripts\python.exe robot.py run --camera 0 --port COM5
~~~

- Force one face at a time during enrollment. In the camera window, capture at least 10 separate frames per volunteer with keys 1, 2 or 3. Vary head angle and lighting slightly. Press S to train and save. Use Q to exit. Keep the fourth test volunteer out of training.
- If the camera does not open, close other camera apps, check Windows camera access, and try camera index 1. Start with a front-facing, evenly lit face. A detected face has a green box.
- Record LBPH distances from fresh test frames for logged volunteers and the unknown volunteer. Lower means closer. The default threshold of 55 is provisional. Change it with `--threshold` only if the recorded distances justify it. If the groups overlap, change conditions or enrollment samples and repeat the validation.
- Confirm all three IDs, an unknown visitor, an empty view, and two faces. Compare the camera window and board. Capture brief clips and fill in the test sheet.
- Accepted crop digests append to private/face_hashes.txt; the classifier is saved locally in private/faces.yml. The program makes no still-image files. Use freshly consented volunteers and agreed footage. Keep the model, digests and footage out of Git. Use a separate permission decision for public video. Agree on a retention period and clear the private folder at the end of that period.

### If the kit camera exposes a Yahboom Wi-Fi video stream

Install the dependencies while online, then connect Windows to the camera's own hotspot. With the existing camera configuration, first verify live video in a browser. [Yahboom's micro:bit Wi-Fi camera guide](https://www.yahboom.net/study/ESP32Cam/11140) gives `http://192.168.4.1:81/stream` as the hotspot example. Use the actual URL that shows live video. Do not substitute this example for a different model's documented address.

After connecting to the camera's Wi-Fi, the optional HTTP probe needs only Python's standard library. It checks for JPEG delivery without decoding or saving an image. The camera firmware and micro:bit do not need to be reflashed for this check.

~~~powershell
python robot.py stream-probe http://192.168.4.1:81/stream
~~~

A successful HTTP probe prints `JPEG image received`. Confirm moving live video in the browser, then use the OpenCV check below to verify that the application can decode it.

Close the browser preview after the check. These commands use the verified video stream as input while the micro:bit display communicates over USB. Run this path if the course allows host-side recognition.

~~~powershell
$stream = 'http://192.168.4.1:81/stream'
.\.venv\Scripts\python.exe robot.py camera-check --stream $stream
.\.venv\Scripts\python.exe robot.py enroll --stream $stream
.\.venv\Scripts\python.exe robot.py run --stream $stream --screen-only
.\.venv\Scripts\python.exe robot.py run --stream $stream --port COM5
~~~

The first command prints a frame's dimensions and closes the camera without saving the image. If the stream works only with the vendor sample loaded on the micro:bit, confirm that it still starts after flashing the project's USB firmware before adopting this path. Keep the sample HEX available for restoration.

## 4. Final verification

The USB camera route is a bench implementation until the actual kit and course rules are confirmed. Record date, hardware model, tested scenario, expected value, actual value and outcome in the Test Log. Record any camera or kit substitution in the report.

Take evidence of the kit layout, LED test, complete recognition loop, Python output with a digest, real sprint records, and Git history. Keep terminal and captured screenshots in English for submission.
