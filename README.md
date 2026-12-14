# ProjectRobot2 2026

The mini-car uses a Yahboom K210 camera to match three enrolled faces. The micro:bit receives the result over the car's serial connection and displays the corresponding digit.

## Run the demonstrated build

1. Keep the supplied K210 models on the camera card. The file `firmware/k210/main.py` is a copy of the program used at the card root. It loads `KPU/yolo_face_detect/face_detect_320x240.kmodel`, `KPU/face_recognization/ld5.kmodel` and `KPU/face_recognization/feature_extraction.kmodel`. The camera program builds on the [Yahboom face recognition example](https://www.yahboom.net/study/Tinybit-Pro/7724/).
2. On the micro:bit, use `firmware/k210_main.py` as the main script. The receiver uses P1 for TX and P2 for RX at 115200 baud. The LED starts at 0. Refit the board with the car switched off and use the original camera cable.
3. Power on the car. Show one face at a time and press K1 once when the white box appears. Check that the count increases. Repeat for the other two people. Enrolment lasts until the camera restarts.
4. Show each person again. After three consecutive matches for the same slot, check the camera's TX number against the LED. The camera reports the hash result separately. A digit alone does not confirm a successful hash.

| Symbol | Meaning |
| --- | --- |
| 1, 2, 3 | Camera slots 00, 01 and 02 respectively |
| ? | The camera sent an unmatched or pending result |
| 0 | Start-up or 900 ms without a recognised status frame |

The K210 hashes 1,024 grayscale bytes from a 32 × 32 face crop with SHA-256. The camera displays a status and sends a short result frame. The script keeps the enrolled features in RAM and does not save the face crop or the digest to the card.

## Project files

- See `START_HERE.md` for the separate Windows bench tests.
- Run `python -m unittest discover -s tests -v` for the dependency-free checks.
- Use `agile/Sprint_Tracker.xlsx` for the backlog, remaining tasks, and test records.
- Keep participant footage in `evidence/` and any local bench models in `private/`. Both directories are excluded from Git.
