# ProjectRobot2 2026

Coursework starter for a micro:bit mini-car face identification demonstration.

The USB demonstration route uses a Windows Python host and a micro:bit running MicroPython. The host captures and identifies enrolled volunteers, sends a symbol over USB, and hashes the accepted face crop. The micro:bit acknowledges each symbol and updates its LED matrix. The board can also demonstrate the LED sequence independently with button A.

| Symbol | Meaning |
| --- | --- |
| 1, 2, 3 | An enrolled volunteer matched the configured threshold |
| ? | Unknown identity or multiple faces |
| 0 | No face, idle, or normal application exit |

- See `START_HERE.md` for Windows setup, flashing, enrollment, and troubleshooting.
- Run `python -m unittest discover -s tests -v` for the dependency-free checks.
- Use `agile/Sprint_Tracker.xlsx` for the backlog, remaining tasks, and test records.
- Keep `private/` and personal evidence off GitHub. The saved LBPH model contains face-derived features. Crop digests represent exact bytes, so distinct live frames of one participant can produce different digests.

The previous project used the Tiny:bit motor library. See [hardware options](HARDWARE_OPTIONS.md) for the optional K210 route, the separate WiFi camera check and the conditions for the USB bench route. Confirm which camera is physically installed before selecting firmware.
