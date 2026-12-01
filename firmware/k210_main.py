"""Alternative micro:bit firmware for a confirmed Yahboom K210 kit."""

# Protocol reference: https://github.com/YahboomTechnology/K210-Module/blob/main/main.ts

IDLE = "0"
MAX_FRAME = 40
ID_TIMEOUT_MS = 900


def face_symbol(payload):
    if len(payload) < 4 or payload[:3] != b"$08":
        return None
    if payload[3:4] == b"N":
        return "?"
    if len(payload) < 6 or payload[3:4] != b"Y":
        return None
    return {b"00": "1", b"01": "2", b"02": "3"}.get(bytes(payload[4:6]), "?")


class FaceFrames:
    def __init__(self):
        self.pending = bytearray()

    def feed(self, data):
        symbols = []
        for byte in data:
            if byte == 36:
                self.pending = bytearray(b"$")
            elif byte == 35 and self.pending:
                symbol = face_symbol(self.pending)
                if symbol is not None:
                    symbols.append(symbol)
                self.pending = bytearray()
            elif self.pending:
                if len(self.pending) >= MAX_FRAME:
                    self.pending = bytearray()
                else:
                    self.pending.append(byte)
        return symbols


def main():
    from microbit import display, pin1, pin2, running_time, sleep, uart

    # Yahboom's standard K210 example: P1 is TX and P2 is RX.
    uart.init(baudrate=115200, tx=pin1, rx=pin2)
    frames = FaceFrames()
    current = IDLE
    last_frame = running_time()
    display.show(current)

    while True:
        chunk = uart.read()
        if chunk:
            for symbol in frames.feed(chunk):
                last_frame = running_time()
                if symbol != current:
                    current = symbol
                    display.show(current)
        if current != IDLE and running_time() - last_frame >= ID_TIMEOUT_MS:
            current = IDLE
            display.show(IDLE)
        sleep(10)


if __name__ == "__main__":
    main()
