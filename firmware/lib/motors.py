"""Core 0. Sample two infrared sensors and step the two ULN2003A drivers."""

from time import sleep_ms, ticks_diff, ticks_us

from machine import ADC, Pin

from lib.control import HALF_STEPS, wheel_rates


class MotorControl:
    def __init__(self, state):
        self.state = state
        self.sensors = []
        for gpio in (27, 26):
            self.sensors.append(ADC(Pin(gpio)))
            Pin(gpio, Pin.IN, Pin.PULL_UP)
        self.emitter = Pin(2, Pin.OUT, value=0)
        self.wheels = [
            [Pin(gpio, Pin.OUT, value=0) for gpio in group]
            for group in ((9, 8, 7, 6), (18, 19, 20, 21))
        ]

    def release(self):
        self.emitter.off()
        for wheel in self.wheels:
            for pin in wheel:
                pin.off()

    def sample(self, on):
        self.emitter.value(on)
        sleep_ms(1)
        return [adc.read_u16() * 3.3 / 65535 for adc in self.sensors]

    def run(self):
        phase = [0, 0]
        last = [ticks_us(), ticks_us()]
        speed = 0
        try:
            while not self.state.end:
                if not self.state.IsMoving():
                    self.release()
                    self.state.SetCurrentSpeed(0)
                    speed = 0
                    sleep_ms(20)
                    continue
                speed += (self.state.GetSpeed() - speed) / 100
                rates = wheel_rates(speed, self.sample(1), self.sample(0))
                self.state.SetCurrentSpeed(sum(rates) / 20)
                now = ticks_us()
                for i, rate in enumerate(rates):
                    if rate <= 0:
                        continue
                    if ticks_diff(now, last[i]) >= 1000000 / rate + 1000:
                        for pin, value in zip(self.wheels[i], HALF_STEPS[phase[i]]):
                            pin.value(value)
                        phase[i] = (phase[i] + 1) % len(HALF_STEPS)
                        last[i] = now
        finally:
            self.release()
