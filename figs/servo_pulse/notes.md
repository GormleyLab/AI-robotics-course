# servo_pulse: how a servo is told where to go

## What it is for

Electronics guide, chapter 2 (`docs/electronics/electronics-2-servos.md`),
the control-signal section. Web profile (552 pt), with an animation
(`out/servo_pulse_web.mp4`).

## The claim, in one sentence

A servo gets one pulse every 20 ms, and the width of that pulse, between
500 and 2500 µs, sets the angle of its horn between 0° and 180°.

## Invariants (asserted in figure.py)

- The angle is linear in the pulse width and passes through the three
  anchor points: 500 µs = 0°, 1500 µs = 90°, 2500 µs = 180°.
- The pulses are drawn to scale: the pulse drawn is width / 20 ms of the
  period drawn (7.5 % at 1500 µs), and the two pulses are exactly one
  period apart.
- Every width label the animation can show is paired with the angle label
  the mapping gives for it.
- The horn is drawn at the angle the label states.

## Facts and sources

- Standard hobby-servo signal: a pulse repeated at 50 Hz (every 20 ms)
  whose width encodes the target position.
- The course uses the `Arduino_HardwareServo` library on the Uno Q, whose
  default range is 500 to 2500 µs for 0° to 180° (see the plan's research
  table: "Arduino recommends `Arduino_HardwareServo` on the Uno Q (500–2500
  µs, PWM pins only)"). So 1500 µs is 90°.

## Simplifications (say so in the chapter text)

- The MG996R's real travel for 500 to 2500 µs is not exactly 180°; sources
  disagree (120°, 159°, 180°) and the chapter should give the value
  measured on the course's servos. The figure shows the mapping the library
  uses, not a measurement.
- Which way the horn turns as the pulse gets wider depends on the servo.
  The drawing uses a protractor: 0° to the right, 180° to the left.
- The horn is shown following the pulse at once. A real servo takes a
  moment to get there.
- The servo is drawn from above with its case hanging below the shaft.

## Animation

The pulse width goes 500 → 1500 → 2500 → 1500 µs, pausing at each. Both
pulses on the track widen together, the bracket and its µs label follow
(the label counts in steps of 100 µs), and the horn turns to the matching
angle with its own label. It ends on the static figure (1500 µs, 90°) and
holds for 2 s.
