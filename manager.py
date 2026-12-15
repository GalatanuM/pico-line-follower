"""Preview HC-05 commands locally or send one to a paired serial port."""

import argparse
import time

from firmware.lib.control import apply_command, wheel_rates
from firmware.lib.message import Decoder, Message
from firmware.lib.state import State


def command(action, speed=None):
    if action == "speed":
        if speed is None or not 0 <= speed <= 100:
            raise ValueError("speed requires a level between 0 and 100")
        data = f"2:{speed}"
    else:
        if speed is not None:
            raise ValueError("Only speed accepts a numeric argument")
        data = {"start": "1", "stop": "0", "end": "-1"}[action]
    return Message("M", 1, 255, 3, data).encode()


def demo():
    state, decoder = State(), Decoder()
    for action, level in [
        ("start", None),
        ("speed", 30),
        ("stop", None),
        ("end", None),
    ]:
        packet = command(action, level)
        (message,) = decoder.feed(packet)
        apply_command(state, message)
        print(f"{action:6}  {packet.hex(' ')}  target={state.GetSpeed()}")
        if action == "speed":
            for pair in [(1.5, 1.5), (0.1, 1.5), (1.5, 0.1)]:
                rates = wheel_rates(state.GetSpeed(), pair, (3.0, 3.0))
                print(
                    f"        LED on {pair} V  ->  left {rates[0]:.0f}, right {rates[1]:.0f}"
                )


def transmit(port, packet):
    import serial

    with serial.Serial(port, baudrate=9600, timeout=0.1, write_timeout=2) as link:
        link.write(packet)
        link.flush()
        print("Sent", packet.hex(" "))
        decoder = Decoder()
        deadline = time.monotonic() + 1.5
        while time.monotonic() < deadline:
            for reply in decoder.feed(link.read(64)):
                print("Received", reply.data.decode("utf-8", errors="replace"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["demo", "start", "speed", "stop", "end"])
    parser.add_argument("level", type=int, nargs="?")
    parser.add_argument("--port", help="Paired Bluetooth serial port, e.g. COM8")
    args = parser.parse_args()
    if args.action == "demo":
        if args.port or args.level is not None:
            parser.error("demo takes no port or speed")
        demo()
    else:
        try:
            packet = command(args.action, args.level)
        except ValueError as exc:
            parser.error(str(exc))
        if args.port:
            transmit(args.port, packet)
        else:
            print("Preview only", packet.hex(" "))
