# Chapter 3: The Arduino Uno Q

**14:125:444 Smart Prosthetics and Robotic Systems** — Dr. Adam Gormley

[← Chapter 2: Servo motors and PWM](electronics-2-servos.md) · [Electronics guide](electronics-guide.md) · [Chapter 4: Wiring the arm →](electronics-4-wiring.md)

---

The arm is controlled by an **Arduino Uno Q**. It has the shape and pin layout of a classic
Arduino Uno, but it is two computers on one board. This chapter explains what each one
does, how they talk to each other, and the electrical rules for its pins. Several of
those rules differ from the classic Uno, and most Arduino tutorials online were written
for the classic board.

## Two computers on one board

![The Uno Q's two processors: a Linux computer that runs Python, and a microcontroller that runs the sketch and drives the pins, joined by the Bridge](../../figs/uno_q_architecture/out/uno_q_architecture_web.png)

| | Microprocessor (MPU) | Microcontroller (MCU) |
|---|---|---|
| Chip | Qualcomm QRB2210, four cores at 2.0 GHz | STM32U585, one core at 160 MHz |
| Runs | Debian Linux | Your Arduino sketch |
| Memory | 2 or 4 GB RAM, 16 or 32 GB storage | 786 KB RAM, 2 MB flash |
| Good at | Python, cameras, AI models, Wi-Fi, files | Exact timing, reading and driving pins |
| Programs | Python scripts | C++ sketches |

Why two? Each is bad at the other's job. Linux runs many programs at once and can pause
yours for a few milliseconds at any moment. That is harmless for Python, but it would
ruin a train of step pulses that have to arrive hundreds of microseconds apart. The
microcontroller runs one program and nothing else, so its timing is exact, but it could
never run a vision model.

The arm uses both:

- The **sketch**, on the microcontroller, makes the STEP pulses and the servo signal and
  reads the limit switches.
- The **Python script**, on the Linux side, decides where the arm should go. Later in the
  course it will also read the camera and talk to an AI model.

The header pins on the board, the ones the CNC shield plugs into, all belong to the
microcontroller.

## The Bridge

The two processors are connected by a serial link inside the board. A piece of software
called the **Bridge** uses that link so one side can call a function on the other side.

![Animation of a Bridge call: Python calls set_gripper by name, the message crosses the Bridge, the sketch runs the matching function and the pulse on pin D9 changes, and the reply returns to Python, about 6 ms there and back](../../figs/bridge_call/out/bridge_call_web.png)

The sketch **provides** a function under a name, and Python **calls** it by that name:

```cpp
// In the sketch (microcontroller)
Bridge.provide("set_gripper", setGripper);
```

```python
# In main.py (Linux)
Bridge.call("set_gripper", 90)
```

A call takes about 6 ms to go there and back on our board. That is fast enough to send a
command such as "move joint 2 to 30°", and far too slow to send individual step pulses.
So the rule for the arm is: **Python sends targets, the sketch makes pulses.**
[Chapter 7](electronics-7-python.md) builds this.

## Powering the board

| Input | Voltage | Notes |
|---|---|---|
| **USB-C** | 5 V | The normal way. Use a supply or port that can give 3 A |
| 5V pin | 5 V | From a regulated 5 V supply |
| VIN pin | 7 to 24 V | Regulated down on the board |

The Uno Q has **no barrel jack**. In this course it is powered through USB-C, from your
laptop or from a USB-C charger.

> **Caution:** The 12 V motor supply connects to the CNC shield's screw terminal, never
> to the Uno Q. The shield keeps motor power and the Arduino's power separate.

## The pins

![The Uno Q's two header rows with every pin named: the pins the arm uses are marked with their job, PWM pins carry a tilde, and D3 and A0 to A5 are marked never above 3.3 V](../../figs/uno_q_pinout/out/uno_q_pinout_web.png)

The headers have the same layout as a classic Uno, which is why a shield made for the
Uno fits.

| Pins | What they do |
|---|---|
| D0 to D13 | Digital inputs and outputs |
| D3, D5, D6, D9, D10, D11 | Also PWM outputs (`analogWrite`), 500 Hz |
| A0 to A5 | Analog inputs. They also work as digital pins |
| D0, D1 | Serial port `Serial1` (RX, TX) |
| D20, D21 | I²C (SDA, SCL) |
| 5V, 3V3, GND, VIN | Power |
| RESET, IOREF, AREF, BOOT | Not used in this guide |

### The pins are 3.3 V

This is the most important difference from the classic Uno, which is a 5 V board.

- A pin set **high** gives **3.3 V**, not 5 V.
- Most digital pins tolerate a 5 V signal coming in. **D3 does not**: never put more than
  3.3 V on it.
- **The analog pins A0 to A5 must never see more than 3.3 V.** A potentiometer or sensor
  on an analog pin has to be powered from the **3V3** pin, not the 5V pin.

> **Caution:** Many online tutorials wire a potentiometer between 5V and GND and read it
> on A0. On the Uno Q that can damage the pin. Use 3V3.

### Analog inputs

`analogRead(pin)` measures a voltage between 0 and 3.3 V. By default it returns a number
from **0 to 1023** (10 bits), like a classic Uno. The converter is more precise than
that: `analogReadResolution(14)` makes `analogRead` return 0 to 16383.

### The on-board LEDs

The board has four RGB LEDs and an 8 × 13 LED matrix. There is **no LED on pin 13**.

- LEDs 1 and 2 belong to Linux. LED 2 shows system status.
- **LEDs 3 and 4 belong to the sketch.** Each has three colour channels with their own
  names: `LED3_R`, `LED3_G`, `LED3_B`, `LED4_R`, `LED4_G`, `LED4_B`.
- `LED_BUILTIN` is the red channel of LED 3.
- The LEDs are **active low**: `digitalWrite(LED_BUILTIN, LOW)` turns the LED **on**, and
  `HIGH` turns it off. This is the reverse of a classic Uno.
- The matrix shows the Arduino logo for 20 to 30 seconds while Linux starts.

## The pins the arm uses

The CNC shield decides which pin goes to which driver socket. This is the pin map used by
every program in this guide:

| Signal | Pin | On the shield |
|---|---|---|
| Joint 1 STEP, DIR | D2, D5 | X socket |
| Joint 2 STEP, DIR | D3, D6 | Y socket |
| Joint 3 STEP, DIR | D4, D7 | Z socket |
| Joint 4 STEP, DIR | D12, D13 | A socket |
| ENABLE, all drivers (low = on) | D8 | EN |
| Gripper servo signal | D9 | X endstop pins |
| Limit switches, joints 1 to 4 | D10, D11, A0, A1 | Y and Z endstop pins, Abort, Hold |

## Things that differ from a classic Uno

If you have used an Arduino before, or you are following a tutorial written for the
classic Uno, check this list first.

| Classic Uno | Uno Q |
|---|---|
| 5 V pins | **3.3 V pins** |
| LED on pin 13, on when high | No LED on 13. `LED_BUILTIN` is LED 3 red, **on when low** |
| Barrel jack | None. USB-C |
| `Servo` library | `Arduino_HardwareServo` library ([Chapter 6](electronics-6-programming.md)) |
| Programmed from the Arduino IDE | Programmed from **Arduino App Lab** ([Chapter 5](electronics-5-app-lab.md)) |
| `Serial` goes down the USB cable | `Serial` goes to App Lab's Serial Monitor, through the Bridge |
| `loop()` repeats as fast as the code allows | With the Bridge running, `loop()` repeats about 900 times a second ([Chapter 7](electronics-7-python.md) explains why this matters for motors) |

## Key points

- The Uno Q is a Linux computer and a microcontroller on one board. Python runs on the
  first, your sketch on the second, and the Bridge connects them.
- Python sends targets. The sketch makes pulses.
- The pins are **3.3 V**. Never put 5 V on D3 or on any analog pin.
- The built-in LEDs turn on when their pin is **low**.
- Motor power never goes to the Uno Q.

## Sources

- Arduino, [UNO Q user manual](https://docs.arduino.cc/tutorials/uno-q/user-manual/): processors, power inputs, pins, LEDs, Bridge.
- Arduino, [UNO Q power specification](https://docs.arduino.cc/tutorials/uno-q/power-specification/) and [datasheet](https://docs.arduino.cc/resources/datasheets/ABX00162-datasheet.pdf): voltage limits and which pins tolerate 5 V.
- Measured on a course board (4 GB, App Lab 1.0.0, Zephyr core 1.1.0): Bridge call time, the default `analogRead` range, and the `loop()` rate.
