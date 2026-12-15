"""Core 1. Receive HC-05 commands and log infrared traffic."""

from time import sleep_ms, ticks_diff, ticks_ms

from machine import UART, Pin
from rp2 import PIO, StateMachine, asm_pio

from lib.control import apply_command
from lib.message import Decoder, Message


@asm_pio(sideset_init=PIO.OUT_LOW)
def carrier():
    # The idle-high UART signal suppresses the 38 kHz optical carrier.
    label("start")  # noqa: F821
    jmp(pin, "start").side(0)[15]  # noqa: F821
    jmp("start").side(1)  # noqa: F821


class Communication:
    def __init__(self, state):
        self.state = state
        self.radio = UART(0, 9600, tx=Pin(0), rx=Pin(1))
        self.infrared = UART(1, 3600, tx=Pin(4), rx=Pin(5))
        self.modulator = StateMachine(
            0, carrier, freq=17 * 38000, sideset_base=Pin(3), jmp_pin=Pin(4)
        )
        self.infrared.init(3600, tx=Pin(4), rx=Pin(5))
        self.modulator.active(1)

    def send_ir(self, message):
        self.infrared.write(message.encode() + b"\r\n")

    def run(self):
        bluetooth, infrared = Decoder(), Decoder()
        last = ticks_ms()
        try:
            while not self.state.end:
                if self.radio.any():
                    for command in bluetooth.feed(self.radio.read() or b""):
                        apply_command(self.state, command)
                if self.infrared.any():
                    for message in infrared.feed(self.infrared.read() or b""):
                        if message.source in (ord("S"), ord("R")):
                            print("IR", chr(message.source), message.data)
                if self.state.IsMoving() and ticks_diff(ticks_ms(), last) >= 1000:
                    data = "Speed: {}".format(int(self.state.GetCurrentSpeed()))
                    self.radio.write(Message("R", 1, 0, 0, data).encode() + b"\r\n")
                    last = ticks_ms()
                sleep_ms(10)
        finally:
            self.state.End()
            self.modulator.active(0)
