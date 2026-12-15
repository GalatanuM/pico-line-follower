<h1 align="center">Pico line follower</h1>
<p align="center"><strong>Two infrared sensors steer two stepper motors. A second core handles the radio.</strong></p>
<p align="center"><a href="#try-it-on-a-laptop">Run the demo</a> · <a href="docs/hardware.md">Build and wire</a> · <a href="docs/protocol.md">Decode a packet</a> · <a href="#the-team">Meet the team</a></p>

<table>
  <tr>
    <td width="64%"><img src="docs/controller.png" width="540" alt="The Pico controller board with a vertical HC-05 module and two driver chips"></td>
    <td width="36%"><img src="docs/robot.png" width="302" alt="Assembled two-wheel robot seen from the front with its reflectance sensor below the board"></td>
  </tr>
  <tr><td>Pico, HC-05 and two stepper drivers on perfboard</td><td>Assembled robot, front view</td></tr>
</table>

We built this robot for the Microprocessor Systems course at Gheorghe Asachi Technical University of Iași. It tracks a line with an infrared LED and two receivers. A laptop sends commands over Bluetooth, while a separate infrared channel listens for signals from the track.

## Try it on a laptop

Use Python 3.12. The demo and tests use the standard library and leave all serial ports closed.

```sh
git clone https://github.com/GalatanuM/pico-line-follower.git
cd pico-line-follower
python manager.py demo
python -m unittest discover -s tests -v
```

The demo encodes a start command, a speed change, a stop and a shutdown. It sends those bytes through the same parser the robot uses. At speed 30 it feeds three **simulated** sensor pairs into the steering function, with a 3.0 V reference on both channels.

| Left sensor | Right sensor | Left wheel demand | Right wheel demand |
| ---: | ---: | ---: | ---: |
| 1.5 V | 1.5 V | 150 | 150 |
| 0.1 V | 1.5 V | 150 | 0 |
| 1.5 V | 0.1 V | 0 | 150 |

The lower reading slows the **opposite** wheel. The values above are inputs to the step scheduler. Actual wheel speed depends on coil timing, sampling and load.

## Inside the robot

```mermaid
flowchart LR
    PC["Python manager"] <-->|HC-05| Radio["Core 1 · Serial links"]
    Track["Track signal"] -->|TSOP45| Radio
    Radio <-->|Shared state| Drive["Core 0 · Motor control"]
    Sensors["Two IR receivers"] -->|ADC1 + ADC0| Drive
    Drive --> Left["ULN2003A · Left wheel"]
    Drive --> Right["ULN2003A · Right wheel"]
```

- [Motor loop](firmware/lib/motors.py) samples each sensor with the LED on and off, ramps towards the requested speed and schedules one of eight half-step patterns per wheel.
- [Control logic](firmware/lib/control.py) converts the voltage ratios into independent wheel demands. This implementation uses proportional scaling.
- [Communications](firmware/lib/communication.py) runs on the other RP2040 core. UART0 talks to the HC-05. UART1 and a PIO state machine handle the infrared channel. Received track messages are logged.
- [Packet decoder](firmware/lib/message.py) accepts split packets and checks the length and CRC before a command can change the [shared state](firmware/lib/state.py).

Follow the [hardware guide](docs/hardware.md) for the [KiCad schematic](hardware/pico_w_pinout.kicad_sch), pin assignments, upload steps and first bench test. The [wire format](docs/protocol.md) explains how to add a controller in another language.

## The team

| Contributor | Work on the original project |
| --- | --- |
| **Marco-Ionuț Gălățanu** | Circuit assembly, technical drawings, line sensing and Bluetooth communication |
| Eduard Constantin Minea | Infrared communication and documentation |
| Rareș Gabriel Petrișor | System architecture, communication integration and control design |
| Teodor Ștefan Zaharia | CRC-8, stepper control and documentation |

## Contributing

Run the tests above, add a regression case for a change and open a pull request. For hardware changes, include the Pico model, MicroPython version, wiring changes and a short description of the bench test. The next useful measurements are sensor readings on different surfaces and wheel rates under load.

This release keeps the original command bytes, half-step sequence and sensor mapping. It adds a desktop demo, a configurable serial port, length-based packet reassembly, input validation and shutdown cleanup. Hardware changes still need bench verification.

[MIT license](LICENSE) · [Marco's portfolio](https://galatanum.github.io/#work)
