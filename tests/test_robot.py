import unittest

from firmware.lib.control import HALF_STEPS, apply_command, wheel_rates
from firmware.lib.message import Decoder, Message, crc8
from firmware.lib.state import State
from manager import command


class PacketTests(unittest.TestCase):
    def test_original_manager_packets(self):
        for action, level, expected in [
            ("start", None, "5555553301fe4d01ff0331b1"),
            ("speed", 30, "5555553304fb4d01ff03323a333036"),
            ("speed", 80, "5555553304fb4d01ff03323a383015"),
            ("stop", None, "5555553301fe4d01ff0330ef"),
            ("end", None, "5555553302fd4d01ff032d31af"),
        ]:
            packet = command(action, level)
            self.assertEqual(packet.hex(), expected)
            self.assertEqual(Message.decode(packet).encode(), packet)

    def test_crc_reference(self):
        self.assertEqual(crc8(b"123456789"), 0xA1)
        for value in range(256):
            expected = value
            for _ in range(8):
                expected = (expected >> 1) ^ (0x8C if expected & 1 else 0)
            self.assertEqual(crc8(bytes([value])), expected)

    def test_packet_boundaries(self):
        for payload in [b"", b"UUU3\r\n", bytes(range(255))]:
            packet = Message("S", 0, 1, 255, payload).encode()
            self.assertEqual(Message.decode(packet).data, payload)
        with self.assertRaises(ValueError):
            Message("M", 0, 1, 0, bytes(256))

    def test_crc_length_and_recovery(self):
        packet = command("start")
        for idx in [0, 4, 5, 10, 11]:
            damaged = bytearray(packet)
            damaged[idx] ^= 1
            with self.assertRaises(ValueError):
                Message.decode(damaged)
            messages = Decoder().feed(bytes(damaged) + command("stop"))
            self.assertEqual([msg.data for msg in messages], [b"0"])

    def test_fragmented_stream_with_trailing_newlines(self):
        decoder = Decoder()
        packets = b"junk" + command("start") + b"\r\n" + command("speed", 30)
        messages = []
        for byte in packets:
            messages.extend(decoder.feed(bytes([byte])))
        self.assertEqual([msg.data for msg in messages], [b"1", b"2:30"])

    def test_invalid_level(self):
        for level in [-1, None, 101]:
            with self.assertRaises(ValueError):
                command("speed", level)


class ControlTests(unittest.TestCase):
    def test_command_sequence(self):
        state = State()
        self.assertFalse(state.IsMoving())
        for action, level, moving, speed in [
            ("start", None, True, 100),
            ("speed", 30, True, 30),
            ("stop", None, False, 0),
            ("start", None, True, 100),
            ("end", None, False, 0),
        ]:
            self.assertTrue(
                apply_command(state, Message.decode(command(action, level)))
            )
            self.assertEqual((state.IsMoving(), state.GetSpeed()), (moving, speed))
        self.assertTrue(state.end)

    def test_foreign_or_invalid_commands(self):
        state = State()
        for source, dest, payload in [
            ("R", 1, "1"),
            ("M", 2, "1"),
            ("M", 1, ""),
            ("M", 1, "2:101"),
            ("M", 1, "2:-1"),
            ("M", 1, "2:abc"),
        ]:
            self.assertFalse(apply_command(state, Message(source, 1, dest, 3, payload)))
        self.assertFalse(state.IsMoving())

    def test_crossed_sensor_mapping(self):
        self.assertEqual(wheel_rates(30, (0.1, 1.5), (3, 3)), (150, 0))
        self.assertEqual(wheel_rates(30, (1.5, 0.1), (3, 3)), (0, 150))
        self.assertEqual(wheel_rates(30, (1.5, 1.5), (3, 3)), (150, 150))
        self.assertEqual(wheel_rates(30, (3, 3), (0, 1)), (300, 0))

    def test_one_coil_changes_per_half_step(self):
        for a, b in zip(HALF_STEPS, HALF_STEPS[1:] + HALF_STEPS[:1]):
            self.assertEqual(sum(x != y for x, y in zip(a, b)), 1)
