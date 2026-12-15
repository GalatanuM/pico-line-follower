# A Bluetooth command, byte by byte

[Manager](../manager.py) · [Shared encoder and decoder](../firmware/lib/message.py) · [Tests](../tests/test_robot.py)

Preview a command without sending it. Run `python manager.py speed 30`.

```text
55 55 55 33   04 fb   4d 01 ff 03   32 3a 33 30   36
   UUU3       size       route          2:30       CRC
```

| Byte offset | Meaning |
| --- | --- |
| 0–3 | ASCII sync marker `UUU3` |
| 4–5 | Payload length N and its complement 255 − N |
| 6 | Source type, `M` manager, `R` robot or `S` track signal |
| 7–9 | Source ID, destination ID and sequence byte |
| 10 through 9 + N | Payload, up to 255 bytes |
| 10 + N | CRC-8 of both length bytes, routing fields and payload |

The checksum uses the reflected polynomial 0x8C with initial value zero. The reference input `123456789` gives 0xA1. The firmware ignores bytes between packets, including optional CRLF after a telemetry packet. It uses the length to avoid treating a newline inside a payload as a delimiter.

## Manager actions

The desktop manager retains the original manager ID 1, broadcast destination 255 and sequence byte 3. The robot accepts manager packets for ID 1 or broadcast. Set `--port` to transmit. Without it the CLI only prints bytes.

| Command | Payload | Result |
| --- | --- | --- |
| `start` | `1` | Enable motion and set target to 100 |
| `speed 30` | `2:30` | Update the target, 0 to 100. Zero also stops motion |
| `stop` | `0` | Stop and allow a later restart |
| `end` | `-1` | Exit both loops until reset |

While moving, the Pico sends an estimated speed roughly once a second to destination 0. The CLI listens for 1.5 seconds after each write. There is no command acknowledgement or automatic stop on loss of the radio link. See the [first motion test](hardware.md#first-motion-test) before trying the commands.
