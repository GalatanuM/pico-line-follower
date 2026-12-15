"""Sensor-to-wheel mapping, shared between the Pico and the desktop demo."""

HALF_STEPS = (
    (1, 0, 0, 1),
    (1, 0, 0, 0),
    (1, 1, 0, 0),
    (0, 1, 0, 0),
    (0, 1, 1, 0),
    (0, 0, 1, 0),
    (0, 0, 1, 1),
    (0, 0, 0, 1),
)


def step_rate(speed, led_on, led_off):
    """Scale the requested speed by the light reading relative to ambient."""
    if led_on < 0.2 or led_off <= 0:
        return 0
    return 10 * speed * min(1.0, led_on / led_off)


def wheel_rates(speed, led_on, led_off):
    # The left sensor controls the right wheel and vice versa.
    left = step_rate(speed, led_on[1], led_off[1])
    right = step_rate(speed, led_on[0], led_off[0])
    return left, right


def apply_command(state, message):
    if message.source != ord("M") or message.destination not in (1, 255):
        return False
    data = message.data
    if data == b"1":
        state.Start()
    elif data == b"0":
        state.Stop()
    elif data == b"-1":
        state.End()
    elif data.startswith(b"2:") and 3 <= len(data) <= 5:
        if not all(48 <= c <= 57 for c in data[2:]):
            return False
        speed = int(data[2:])
        if speed > 100:
            return False
        state.SetSpeed(speed)
    else:
        return False
    return True
