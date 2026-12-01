from microbit import button_a, display, sleep, uart

uart.init(baudrate=115200)
display.show("0")
buffer = b""
overflow = False

while True:
    chunk = uart.read()
    if chunk:
        for byte in chunk:
            if byte == 10:
                if not overflow:
                    command = buffer.rstrip(b"\r")
                    if command == b"PING":
                        uart.write(b"PONG\n")
                    elif command in (b"0", b"1", b"2", b"3", b"?"):
                        display.show(chr(command[0]))
                        uart.write(b"OK " + command + b"\n")
                    else:
                        uart.write(b"ERR\n")
                buffer = b""
                overflow = False
            elif not overflow:
                if len(buffer) < 8:
                    buffer += bytes((byte,))
                else:
                    overflow = True
    if button_a.was_pressed():
        for symbol in "123":
            display.show(symbol)
            sleep(400)
        display.show("0")
    sleep(10)
