# Chapter 1: Stepper motors and the A4988 driver

**14:125:444 Smart Prosthetics and Robotic Systems** — Dr. Adam Gormley

[Electronics guide](electronics-guide.md) · [Chapter 2: Servo motors and PWM →](electronics-2-servos.md)

---

Every joint of the arm is turned by a stepper motor. This chapter explains how a stepper
moves, why it needs a driver board between it and the Arduino, and what the two signals
you will program, **STEP** and **DIR**, do. There is nothing to wire yet. Wiring starts in
[Chapter 4](electronics-4-wiring.md).

## What a stepper motor is

An ordinary DC motor spins freely when you power it. A stepper motor doesn't. It moves in
small, equal **steps**, and it holds still between them. If you ask for 200 steps, the
shaft turns by exactly 200 steps and stops. That is why steppers suit a robot arm: the
program can count steps to know where a joint is, without a sensor on the joint.

The arm uses **NEMA 17** motors. "NEMA 17" only gives the size of the mounting face
(1.7 inches square). The numbers that matter for programming are these:

| | Joints 1, 2, 3 | Joint 4 |
|---|---|---|
| Motor | NEMA 17, 48 mm body | NEMA 17 "pancake", 20 mm body |
| Step angle | 1.8° | 1.8° |
| Full steps per revolution | 200 | 200 |
| Rated current per coil | 2 A | 1 A |
| Wires | 4 (two coils) | 4 (two coils) |

## How the coils turn the rotor

Inside the motor are two parts:

- The **rotor** is a permanent magnet on the shaft. It is the part that turns.
- The **stator** is the ring of electromagnet coils around it. The coils are wired as two
  separate circuits, called **phase A** and **phase B**. That is why the motor has four
  wires: two for each phase.

A coil with current in it becomes a magnet, and the rotor swings round to line up with
it. Reverse the current and the coil's poles swap. The driver turns the motor by changing
the current direction in one phase at a time, in a fixed order of four states. Each
change pulls the rotor one step further round.

![Animation of the four full-step states: both coils are on, one coil's current reverses at each step, and the rotor follows](../../figs/stepper_fullstep/out/stepper_fullstep_web.png)

The picture shows a simplified motor with four stator poles, so each step is a quarter
turn. A real NEMA 17 has 50 teeth on its rotor, which divides each of those quarter
turns by 50. One step is then 360° / 200 = **1.8°**.

Two things follow from this design:

1. **The motor holds its position when it is not moving.** The coils stay on between
   steps, so the rotor is held in place. This is also why a stepper is warm even when it
   is standing still.
2. **Nothing measures where the rotor is.** The program assumes that every step it asked
   for happened. If the load is too heavy, or the steps come too fast, the rotor slips and
   the program doesn't find out. This is called **missing steps**. [Chapter 6](electronics-6-programming.md)
   shows the two ways the arm deals with it: speeding up gently, and finding a known
   position with a limit switch.

## Why the motor needs a driver

An Arduino pin can't run a motor coil. A pin on the Uno Q gives 3.3 V and a few
milliamps. A coil of the arm's motors takes about 1 A from a 12 V supply, and the current
has to be reversed over and over.

A **stepper driver** sits between the two. The arm uses the **A4988**. It takes two
low-power signals from the Arduino, works out which coil to energise and in which
direction, and switches the 12 V supply onto the coils. It also limits the coil current
so the motor doesn't overheat.

## STEP and DIR

The Arduino tells the driver what to do with two wires:

- **STEP**: each time this signal goes from low to high (a **rising edge**), the motor
  moves one step.
- **DIR**: the level of this signal sets the direction. High is one way, low is the
  other.

![Animation of the STEP and DIR signals beside a motor shaft: each rising edge of STEP moves the shaft one step, faster pulses turn it faster, and changing DIR reverses it](../../figs/step_pulses/out/step_pulses_web.png)

Three things to take from the animation:

- **The number of pulses sets the distance.** 800 pulses turn the motor by 800 steps.
- **The pulse frequency sets the speed.** Pulses that come twice as often turn the motor
  twice as fast.
- **The width of a pulse doesn't matter**, as long as the signal stays high for at least
  1 µs and low for at least 1 µs. Those are the A4988's minimums.

> **A common mix-up:** the STEP signal is not PWM. In PWM the *width* of the pulse
> carries the information. Here the width means nothing and the *count* and *frequency*
> of the pulses carry it. PWM does appear in this guide in two other places: inside the
> driver (see [Current limiting](#current-limiting) below) and in the servo signal
> ([Chapter 2](electronics-2-servos.md)).

The driver has a third input, **ENABLE**. When ENABLE is low the driver powers the coils.
When it is high the coils are off and the shaft turns freely by hand. On the arm, one
pin switches all four drivers on and off together.

## Microstepping

A full step of 1.8° is quite coarse, and a motor run in full steps is noisy and jerky. A
driver can do better. Instead of switching each coil fully one way or the other, it can
set the current in each coil to intermediate levels, so the rotor comes to rest *between*
full-step positions. This is **microstepping**.

![Animation comparing full-step and quarter-step drive: the currents in phases A and B change in four coarse states per cycle or in sixteen small levels, and the shaft moves in steps a quarter of the size](../../figs/microstepping/out/microstepping_web.png)

In **quarter-step** mode the driver divides each full step into four. The two coil
currents follow a sine and a cosine in small levels (0, 38 %, 71 %, 92 % and 100 % of the
current limit), and the motor takes 4 × 200 = **800 steps per revolution**. Each pulse on
STEP now moves the shaft 0.45°. The motion is smoother and quieter.

The A4988 reads its microstep setting from three pins, **MS1**, **MS2** and **MS3**:

| MS1 | MS2 | MS3 | Mode | Pulses per motor revolution |
|---|---|---|---|---|
| low | low | low | Full step | 200 |
| high | low | low | Half step | 400 |
| low | high | low | **Quarter step** | **800** |
| high | high | low | Eighth step | 1600 |
| high | high | high | Sixteenth step | 3200 |

All three pins are pulled low inside the module, so a driver with nothing connected to
them runs in full-step mode. **The arm uses quarter step: MS2 high.** On the CNC shield
this is set with a jumper under each driver ([Chapter 4](electronics-4-wiring.md)), not
from the program.

### From pulses to joint angle

The motors drive the joints through belts and a gearbox, so a joint turns more slowly
than its motor:

| Joint | Reduction | Motor revolutions per joint revolution | Pulses per degree of joint (quarter step) |
|---|---|---|---|
| J1 waist | Belt, 20 to 160 teeth | 8 | 800 × 8 / 360 = 17.8 |
| J2 shoulder | Planetary gearbox | 16 | 800 × 16 / 360 = 35.6 |
| J3 elbow | Two belt stages | 16 | 35.6 |
| J4 wrist | Two belt stages | 16 | 35.6 |

So turning the elbow by 90° takes 90 × 35.6 = 3200 pulses. If the pulses arrive at 1600
per second, the move takes 2 seconds.

## Current limiting

A motor coil has a low resistance. Connected straight to 12 V, far too much current would
flow through it. The driver prevents this by switching the supply on and off very
quickly. When the supply is on, the coil current rises. When it reaches the limit, the
driver switches off for a moment and the current falls a little. Then it switches on
again. The current ends up as a small ripple just under the limit.

![Animation of current chopping: the coil current rises while the driver switches the supply on, falls slightly while it is off, and stays as a ripple just under the current limit](../../figs/current_chopping/out/current_chopping_web.png)

This fast on-and-off switching is **pulse-width modulation (PWM)**: the driver controls
the average by changing how long the supply is on. You don't program it. The A4988 does
it by itself. Your part is to **set the limit**, with a small screw (a trimmer
potentiometer) on the module. The trimmer sets a reference voltage, **VREF**, and the
limit follows from it:

**Current limit = VREF / (8 × R<sub>S</sub>)**

R<sub>S</sub> is the value of the two small current-sense resistors on the module. It
differs between manufacturers (0.05 Ω, 0.068 Ω and 0.1 Ω are all common), so you have to
read it off your own board. [Chapter 4](electronics-4-wiring.md) gives the procedure and
the values for the arm.

Setting the limit matters:

- **Too low**, and the motor is weak and misses steps.
- **Too high**, and the motor and the driver overheat. The A4988 can carry about 1 A per
  coil without cooling, and up to 2 A only with a heat sink and moving air.

## The A4988 module

![The A4988 driver module with its sixteen pins grouped by what they do](../../figs/a4988_pinout/out/a4988_pinout_web.png)

| Pins | What they are for |
|---|---|
| **VMOT**, GND | Motor power, 8 to 35 V. The arm uses 12 V |
| **1A**, **1B** | One motor coil |
| **2A**, **2B** | The other motor coil |
| **VDD**, GND | Power for the driver's logic, 3 to 5.5 V |
| **STEP** | One step per rising edge |
| **DIR** | Direction |
| **ENABLE** | Low: coils powered. High: coils off |
| **MS1**, **MS2**, **MS3** | Microstep mode (table above) |
| **RESET**, **SLEEP** | Both must be high for the driver to run. RESET is not connected to anything inside the module, so the usual practice is to join it to SLEEP, which holds it high |
| Trimmer | Sets VREF, and so the current limit |

On the arm you won't wire these pins one by one. The driver plugs into a socket on the CNC
shield, which connects all sixteen for you.

> **Caution:** Never plug in or unplug a motor while the driver has power. The coils
> store energy, and breaking the circuit releases it as a voltage spike that can destroy
> the driver. Switch the 12 V supply off first, every time.

## Key points

- A stepper moves one step per pulse and holds still between pulses. The arm's motors
  take 200 full steps per revolution.
- The Arduino sends **STEP** (one pulse per step) and **DIR** (direction). The pulse count
  sets the distance and the pulse frequency sets the speed.
- The A4988 driver switches the 12 V supply onto the coils and limits their current.
- In quarter-step mode, which the arm uses, one motor revolution is **800 pulses**.
- Nothing checks that a step happened. Pulses that come too fast, or a load that is too
  heavy, make the motor miss steps.

## Sources

- Allegro MicroSystems, [A4988 datasheet](https://www.allegromicro.com/-/media/files/datasheets/a4988-datasheet.pdf): supply ranges, microstep table, STEP timing, current-limit formula.
- Pololu, [A4988 Stepper Motor Driver Carrier](https://www.pololu.com/product/1182): pull-down resistors, the floating RESET pin, current ratings, the warning about unplugging motors.
- How To Mechatronics, [Stepper Motors and Arduino: The Ultimate Guide](https://howtomechatronics.com/tutorials/arduino/stepper-motors-and-arduino-the-ultimate-guide/): a longer introduction with a video.
- Joint reductions: [`CAD/docs/design.md`](../../CAD/docs/design.md), section 1.
