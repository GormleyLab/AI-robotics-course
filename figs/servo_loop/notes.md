# servo_loop: what is inside a hobby servo

## What it is for

Electronics guide, chapter 2 (`docs/electronics/electronics-2-servos.md`),
the opening section on what a servo is. Static, web profile (552 pt).

## The claim, in one sentence

A servo is a small closed-loop system: its control circuit compares the
angle it was asked for with the angle a potentiometer on the output shaft
measures, and drives a DC motor through a gear train until the two match.

## Invariants (asserted in figure.py)

- The blocks form one closed loop: control circuit → DC motor → gear train
  → output shaft → potentiometer → control circuit. Every block has exactly
  one successor, and following the arrows from the control circuit returns
  to it after visiting every block once.
- The control signal enters the loop at the control circuit and nowhere
  else.

## Facts and sources

- A hobby servo contains a DC motor, a reduction gear train, a
  potentiometer coupled to the output shaft and a control circuit. The
  control circuit decodes the pulse width into a target position, compares
  it with the potentiometer's reading and drives the motor in the direction
  that reduces the difference (standard description; the MG996R is of this
  type, with metal gears).
- The control signal is the pulse of `servo_pulse`.

## Contrast with a stepper (for the chapter text, not in the figure)

A stepper has no feedback: the driver moves it one step per pulse and
nothing checks that it got there (open loop). If it is overloaded and
misses steps, nothing notices. A servo measures its own angle and corrects
it (closed loop). The loop is closed inside the servo, though: the Arduino
sends the target and gets nothing back.

## Decisions

- Boxes and arrows only, in the house style; the feedback path is the one
  scarlet element, because the closed loop is the point.
- The dashed outline marks what is inside the servo's case. Only the
  control signal crosses it (power is left out).
