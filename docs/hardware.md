# From the bench to the track

[Overview](../README.md) · [KiCad 8 schematic](../hardware/pico_w_pinout.kicad_sch) · [Serial messages](protocol.md)

## Hardware

The prototype uses a Raspberry Pi Pico (RP2040), two unipolar steppers, two ULN2003A drivers, an HC-05 Bluetooth serial module, two IR receivers around a line-sensing LED, and a second IR LED and TSOP45 receiver for track communication. The team mounted the electronics on perfboard and used an external power source.

The KiCad file records the original classroom prototype. Treat it as a reference drawing. Verify the supply requirements of your exact module variants and the motor supply before connecting power. The HC-05 module symbol and the carrier board used in the prototype can have different supply requirements. Check the [RP2040 datasheet](https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf) and the [TSOP45 series documentation](https://www.vishay.com/docs/82460/tsop45.pdf) for component details.

## Firmware pin map

All numbers below are **GPIO numbers**, in the order used in the code.

| Function | Pico GPIO | Signal |
| --- | --- | --- |
| HC-05 over UART0 | GP0, GP1 | Pico TX to module RX, Pico RX from module TX, 9600 baud |
| Reflectance sensor | GP2 | LED control |
| Left and right inputs | GP27, GP26 | ADC1, ADC0 |
| Infrared serial | GP4, GP5 | UART1 TX monitored by PIO, RX from TSOP45, 3600 baud |
| Modulated output | GP3 | PIO state machine 0, 38 kHz carrier |
| Left motor | GP9, GP8, GP7, GP6 | Driver inputs 1 through 4 |
| Right motor | GP18, GP19, GP20, GP21 | Driver inputs 1 through 4 |

## Upload with Thonny

1. Install the [MicroPython firmware for your Pico](https://micropython.org/download/RPI_PICO/). In Thonny, select the MicroPython Raspberry Pi Pico interpreter and the USB port for the board.
2. Open the file browser. Copy the entire [lib directory](../firmware/lib) to `/lib` on the board, then copy [main.py](../firmware/main.py) to `/main.py`. Check that `/lib/control.py` exists. The desktop manager stays on your computer.
3. Raise the wheels clear of the bench. Restart the board and check Thonny's shell for errors. The firmware should wait for a start packet.
4. Pair the HC-05 with the computer and identify its serial port. In the project root on your computer run `python -m pip install -r requirements.txt` and `python -m serial.tools.list_ports`.
5. Try `python manager.py stop --port COM8` with your own port in place of `COM8`. A successful serial write alone cannot confirm reception.

## First motion test

![The original breadboard reflectance test beside a line of black tape](line-sensor.png)

Keep the wheels raised and power within reach. **Start sets the target to 100 and motion continues after the manager exits.** The protocol has no disconnect watchdog. Check the stop command before placing the robot on the track. Use a single command at a time.

```sh
python manager.py start --port COM8
python manager.py speed 30 --port COM8
python manager.py stop --port COM8
```

While running, pass a strip of dark tape under one receiver and observe the opposite wheel. Repeat with the other side. If the response is reversed, check the sensor order and driver wiring first. The IR cutoff is 0.2 V in [control.py](../firmware/lib/control.py). Measure readings on your track before adjusting it.

The `end` command exits the firmware. Reset the Pico before starting another run. A speed report estimates the control demand from the two sensor ratios. It is not a measurement from an encoder.
