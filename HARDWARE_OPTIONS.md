# Camera bring-up for the reused mini-car

ProjectRobot1 used the micro:bit and the `tinybit` motor-control library. Its four scripts do not identify the installed camera or define its communication protocol. Reuse the existing assembly. Compare the camera label or its original course sample with the choices below before flashing a camera or using external UART pins.

| What the hardware or old sample shows | First check | Prepared code |
| --- | --- | --- |
| Yahboom K210 screen and TF card, with the vendor K210 face recognition example | Back up the TF card contents. Launch the vendor face recognition script on the camera. Confirm the existing micro:bit UART wiring follows the vendor example and produces K210 face ID frames. | `firmware/k210_main.py` parses K210 type 08 messages and maps 00/01/02 to LED 1/2/3. Tested with simulated frames. |
| Yahboom WiFi camera used with YahboomCam | Use the matching course example to verify streaming and ID output. The vendor camera has a separate interface. Confirm access to a recognized crop or an approved export before selecting the hash path. | Use the vendor example for interface verification. The provided K210 parser does not handle this interface. |
| USB or built-in webcam with course approval for computer-assisted recognition | Use `START_HERE.md`. Verify the webcam on Windows and the micro:bit over USB separately. | `robot.py` and `firmware/main.py` implement the bench route. |

## K210 verification

1. Compare the actual device with [Yahboom Tiny:bit Pro face recognition](https://www.yahboom.net/study/Tinybit-Pro/7724/) and its [protocol reference](https://www.yahboom.net/study/Tinybit-Pro/7715/). Use the course-approved camera script to enroll three volunteers in the designated order. Expect IDs 0, 1 and 2 in that vendor example.
2. After confirming the camera and port arrangement, flash the alternative MicroPython source from `firmware/k210_main.py` instead of the USB firmware. The alternative uses external UART. Use one firmware at a time.
3. Compare the camera ID to the LED output. Test an unregistered face and then an empty view. Record full outcomes in the Test Log. Check whether the actual camera script emits an explicit unknown frame and whether it reports multiple faces. The UART receiver cannot infer multiple faces from an ID-only stream.
4. For the hashing requirement, use a sample exported by the confirmed recognition path. Check course acceptance of host-side hashing first. If the camera program exposes the exact accepted crop and exports its bytes, use the following command. A result ID alone does not represent the crop. Record exactly which bytes and format were hashed.

~~~powershell
python hash_sample.py .\private\approved_camera_crop.pgm
~~~

Run the same file again and compare the full digest. Run a second consented sample and verify that its digest differs. Keep both files private and delete them after the agreed retention period. Camera-crop export depends on the installed camera script and has to be validated from that script.

## WiFi camera verification

See [Yahboom Tiny:bit Robot Car Person Recognition](https://www.yahboom.net/study/Tiny_bit/11999/) if the hardware or course documentation identifies the matching module. The vendor example can command vehicle motion on an unknown result, so keep the wheels clear for a first test or disable motion in the course sample before testing. Check which camera output and enrollment methods the actual module supports.
