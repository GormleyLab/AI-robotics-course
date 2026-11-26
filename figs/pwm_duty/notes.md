# pwm_duty: PWM and duty cycle (`analogWrite`)

## What it is for

Electronics guide, chapter 2 (`docs/electronics/electronics-2-servos.md`),
the PWM section. Web profile (552 pt), with an animation
(`out/pwm_duty_web.mp4`).

## The claim, in one sentence

`analogWrite` makes a square wave of fixed frequency whose duty cycle (the
fraction of each period it spends HIGH) you choose, and the average voltage
is the duty cycle times 3.3 V.

## Invariants (asserted in figure.py)

- The dashed average line of each row is at duty × 3.3 V, and the label
  beside it states that voltage.
- Each row's HIGH time is duty × 2 ms in every period; the period is the
  same in all rows (2 ms, 500 Hz).
- The `analogWrite` value of each row is the duty × 255 rounded to a whole
  number: 64, 128, 191 for 25, 50, 75 %.
- Every label the animation can show (25 to 75 % in steps of 5) obeys the
  same two rules.

## Facts and sources

- The Uno Q's microcontroller pins are 3.3 V logic, and its PWM frequency
  is 500 Hz (period 2 ms): the plan's research table and the Arduino Uno Q
  documentation.
- `analogWrite(pin, value)` takes 0 to 255 by default (8 bits):
  duty = value / 255.
- Average voltage of a PWM signal = duty × HIGH voltage.

## Contrast with `servo_pulse` (for the chapter text, not in the figure)

Same idea, a pulse of adjustable width repeated at a fixed frequency, but
the receiver uses it differently. A load driven by `analogWrite` (an LED, a
DC motor) responds to the **average**: more duty, more power. A servo
ignores the average and **reads the width of each pulse itself** (1500 µs
means 90°). The STEP signal of `step_pulses` is a third thing: neither the
width nor the average matters there, only the rising edges.

## Simplifications (say so in the chapter text)

- 64 / 255 is 25.1 %, 128 / 255 is 50.2 % and 191 / 255 is 74.9 %: the
  figure rounds to 25, 50 and 75 % and draws those.
- The average is what a slow load or a voltmeter sees. The pin itself is
  only ever at 0 V or 3.3 V.

## Animation

The top row is shown alone first. Its duty cycle sweeps 25 → 75 → 25 %:
the HIGH part of every period widens and narrows, the dashed average line
rises and falls with it, and the labels count in steps of 5 %. Then the 50 %
and 75 % rows appear below it. It ends on the static figure and holds for
2 s.
