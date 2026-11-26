# Chapter 2: Servo motors and PWM

**14:125:444 Smart Prosthetics and Robotic Systems** — Dr. Adam Gormley

[← Chapter 1: Stepper motors and the A4988 driver](electronics-1-steppers.md) · [Electronics guide](electronics-guide.md) · [Chapter 3: The Arduino Uno Q →](electronics-3-uno-q.md)

---

The arm's gripper is moved by a hobby servo, the **MG996R**. A servo works on a different
principle from a stepper: you tell it an angle and it goes there by itself. This chapter
explains how, and introduces **pulse-width modulation (PWM)**, the kind of signal that
commands it.

## What a servo is

A servo is a small DC motor, a gear train, a position sensor and a control circuit in one
case. The sensor is a potentiometer on the output shaft, so the servo always knows its
own angle. The control circuit compares that angle with the angle you asked for and
drives the motor until the two match.

![What is inside a servo: the control circuit compares the commanded angle with the angle measured by a potentiometer on the output shaft, and drives the motor through the gears until they match](../../figs/servo_loop/out/servo_loop_web.png)

This arrangement is called a **closed loop**, because the measured angle is fed back into
the controller. It has two consequences:

- You command a **position**, not a movement. The servo works out how to get there.
- If something pushes the horn away from its position, the servo pushes back.

A stepper is the opposite, an **open loop**: nothing measures where it is.

| | Stepper (joints) | Servo (gripper) |
|---|---|---|
| You command | Steps to move | Angle to hold |
| Feedback | None: the program counts steps | Built in |
| Range | Unlimited turns | About half a turn |
| Needs | A separate driver (A4988) | Nothing: the driver is inside |
| Wires | 4, to the driver | 3: power, ground, signal |
| At power-on | Position unknown until homed | Goes straight to the commanded angle |

## The control pulse

A servo has three wires:

| Wire colour | Function |
|---|---|
| Brown | Ground |
| Red | Power, 5 to 6 V |
| Orange | Signal |

On the signal wire the Arduino sends one short pulse every 20 ms, which is 50 pulses a
second. **The width of the pulse is the command.** A narrow pulse means one end of the
travel, a wide pulse means the other end, and widths in between give angles in between.

![Animation of the servo signal: one pulse every 20 milliseconds, and as the pulse widens from 500 to 2500 microseconds the servo horn turns from 0 to 180 degrees](../../figs/servo_pulse/out/servo_pulse_web.png)

With the servo library used on the Uno Q, the mapping is:

| Pulse width | `write()` angle |
|---|---|
| 500 µs | 0° |
| 1500 µs | 90° |
| 2500 µs | 180° |

So `gripper.write(90)` makes the Arduino send 1500 µs pulses, and the servo holds the
middle of its travel for as long as the pulses keep coming.

> **TO CONFIRM:** how far the MG996R really turns. Its published specifications disagree:
> different sources give about 120°, 159° and 180° of travel. The angle in `write()` is
> therefore a command on a 0 to 180 scale, not a promise in degrees. Sweep your servo and
> measure what it does before you rely on an angle, and never drive it against its end
> stop.

## PWM in general

The servo signal is one use of **pulse-width modulation**: a signal that switches between
off and on at a fixed frequency, where the information is in how long it stays on. The
fraction of each period that the signal is on is the **duty cycle**.

![Animation of a PWM signal whose duty cycle changes from 25 to 75 per cent, with the average voltage rising and falling with it](../../figs/pwm_duty/out/pwm_duty_web.png)

On an Arduino, `analogWrite(pin, value)` produces PWM. The value runs from 0 (always off)
to 255 (always on), so `analogWrite(pin, 128)` gives a duty cycle of about 50 %. A slow
device such as an LED or a DC motor responds to the *average*, so PWM is a simple way to
dim a light or set a motor's speed from a pin that can only be on or off.

On the Uno Q:

- PWM is available on pins **D3, D5, D6, D9, D10 and D11**.
- The PWM frequency is fixed at 500 Hz, so one period is 2 ms.
- The pin switches between 0 V and 3.3 V.

You have now met four pulsed signals. They are easy to confuse, and only three of them
are PWM:

| Signal | What carries the information |
|---|---|
| STEP, to a stepper driver ([Chapter 1](electronics-1-steppers.md)) | The number of pulses and their frequency. Not PWM |
| Coil current, inside the stepper driver | Duty cycle, set automatically by the driver |
| Servo signal | The pulse width itself, 500 to 2500 µs, read directly by the servo |
| `analogWrite` to an LED or DC motor | Duty cycle, felt as an average |

## The MG996R

| | |
|---|---|
| Supply voltage | 4.8 to 6.6 V |
| Stall torque | 9.4 kg·cm at 4.8 V, 11 kg·cm at 6 V |
| Speed with no load | about 0.17 to 0.19 s per 60° at 4.8 V |
| Stall current | 1.4 A to 2.5 A, depending on the source |
| Gears | Metal |
| Weight | 55 g |

**Stall** means the servo is trying to turn but can't, for example a gripper squeezing a
rigid object. The servo then draws its largest current and heats up fast.

### Powering the servo

The signal wire needs almost no current, but the power wire can draw amps. Arduino's
guidance for the Uno Q is that one small servo can run from the board's 5V pin if the
board has a 5 V, 3 A USB-C supply, and that larger servos need their own supply. The
MG996R is a large servo.

- Power the servo from a **separate 5 to 6 V supply**, not from an Arduino pin.
- **Join the grounds**: the supply's ground, the servo's brown wire and an Arduino GND pin
  must all be connected. Without a shared ground the servo can't read the signal.
- Never connect the servo's red wire to the 12 V motor supply.

The wiring is in [Chapter 4](electronics-4-wiring.md).

> **Caution:** A gripper that closes on an object and keeps pushing is a stalled servo.
> Set the closed angle so the gripper just holds the object, and don't leave it squeezing
> for long.

## Key points

- A servo contains its own sensor and controller. You command an angle and it holds it.
- The command is a pulse every 20 ms. Its width, 500 to 2500 µs, sets the angle.
- PWM means the information is in the on-time of a repeating signal. `analogWrite`
  produces it on six of the Uno Q's pins.
- The MG996R needs its own 5 to 6 V supply, with its ground joined to the Arduino's.

## Sources

- Arduino, [UNO Q user manual](https://docs.arduino.cc/tutorials/uno-q/user-manual/): PWM pins and frequency, servo wiring and power guidance.
- Arduino, [Arduino_HardwareServo library](https://github.com/arduino-libraries/Arduino_HardwareServo): 20 ms period, 500 to 2500 µs pulse range.
- Tower Pro, [MG996R](https://www.towerpro.com.tw/product/mg996r/), and the widely copied [MG996R datasheet](https://www.electronicoscaldas.com/datasheet/MG996R_Tower-Pro.pdf): the specifications above, including the figures that disagree.
- How To Mechatronics, [How Servo Motors Work](https://howtomechatronics.com/how-it-works/how-servo-motors-work-how-to-control-servos-using-arduino/): a longer introduction with a video.
