# step_pulses: what the Arduino sends to a stepper driver

## What it is for

Electronics guide, chapter 1 (`docs/electronics/electronics-1-steppers.md`),
the STEP and DIR section. Web profile (552 pt), with an animation
(`out/step_pulses_web.mp4`).

## The claim, in one sentence

The Arduino sends the driver two signals: every rising edge on STEP moves
the motor one step, the level on DIR sets which way, and the number of
pulses per second sets the speed.

## Invariants (asserted in figure.py)

- The dial's final position is its step size × (rising edges while DIR is
  HIGH − rising edges while DIR is LOW): the pulses drawn and the dial agree.
- The pulse counts and durations drawn give exactly 200 and 800 pulses per
  second, a ratio of 4, and at 800 steps per revolution these are 0.25 and
  1 revolution per second.
- Every pulse has the same width; only the spacing changes.
- DIR changes while STEP is LOW, between two pulses.

## Facts and sources

- A4988 datasheet (Allegro): a low-to-high transition on the STEP input
  advances the motor one increment (a full step or a microstep, as set by
  MS1 to MS3), and the DIR input sets the direction of rotation. Timing
  requirements: STEP minimum HIGH pulse width 1 µs and minimum LOW pulse
  width 1 µs; DIR must be set up 200 ns before the STEP rising edge and held
  200 ns after it.
- Speed: steps per second = pulses per second. With quarter-step
  microstepping on a 200 step motor there are 800 steps per revolution, so
  200 pulses/s is 0.25 rev/s and 800 pulses/s is 1 rev/s.
- This is a pulse train whose **frequency** matters. It is not PWM: the
  width of the pulses carries no information. Do not call it PWM in the
  chapter either. (PWM appears in `current_chopping`, `servo_pulse` and
  `pwm_duty`.)

## Simplifications (say so in the chapter text)

- **The dial's step is exaggerated**: each step is drawn as 15° so single
  steps can be seen. At 800 steps per revolution a real step is 0.45°. The
  figure says so under the dial.
- The time axis is to scale within the figure (the fast pulses really are 4
  times closer together) but the animation is slowed down enormously: the
  40 ms drawn takes 12 s to play.
- Pulses are drawn 0.5 ms wide so they can be seen. Any width from 1 µs up
  works.
- Which way the motor turns for DIR HIGH depends on how the coils are
  wired, so the figure says "one direction" and "reversed", not clockwise.
- Real code ramps the speed up and down (chapter 6); this figure jumps
  between two speeds to show one idea.

## Animation

A cursor sweeps the tracks left to right at constant speed, revealing them:
three slow pulses, twelve fast ones, then DIR goes LOW and eight more fast
pulses turn the dial back. The dial's pointer moves one step at each rising
edge the cursor passes. It ends on the static figure (pointer 7 steps from
the start mark) and holds for 2 s.
