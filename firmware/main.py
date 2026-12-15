"""Copy this file and lib/ to the root of a MicroPython Raspberry Pi Pico."""

from _thread import start_new_thread
from time import sleep_ms

from lib.communication import Communication
from lib.motors import MotorControl
from lib.state import State


def main():
    state = State()
    motors = MotorControl(state)
    communication = Communication(state)
    try:
        start_new_thread(communication.run, ())
        motors.run()
    finally:
        state.End()
        motors.release()
        sleep_ms(50)


if __name__ == "__main__":
    main()
