# Acceptance review, 14 December 2026

The front camera and micro:bit are attached to the same mini-car. The trial uses photographs on a computer monitor. All processing for the demonstrated path takes place on the car.

| Check | Required observation | Evidence |
| --- | --- | --- |
| Assembly | Camera LCD and micro:bit LED matrix visible together | Presentation slide 2 |
| Enrolment | K1 stores one detected face per slot until 3/3 | LCD counter visible in the recordings |
| Three assigned digits | Slots 00, 01 and 02 produce 1, 2 and 3 | Slides 6 to 8 |
| Unregistered face | White detection box and question mark | Slide 9 |
| Hash | Each stable match produces SHA-256 OK on the LCD | Slides 6 to 8 |
| Interrupted detection | The display returns to 0 when a result times out | First portrait recording |

A green box alone is insufficient to verify a hash. Check the yellow status line separately. The receiver ignores a multiple-face frame and times out to 0. A dedicated two-face trial remains unrecorded. The recorded results do not measure performance with live subjects.
