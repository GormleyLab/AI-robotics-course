# bridge_call: one call across the Bridge

## What it is for

Electronics guide, chapter 3 (`docs/electronics/electronics-3-uno-q.md`),
"The Bridge". Web profile (552 pt), with an animation
(`out/bridge_call_web.mp4`).

## The claim, in one sentence

Python calls a function in the sketch by name: the message crosses the
Bridge, the sketch runs the function it provided under that name, a pin
changes, and a reply comes back, about 6 ms after the call was made; that
is fast enough for a target and far too slow for single pulses, so Python
sends targets and the sketch makes pulses.

## Invariants (asserted in figure.py)

- The name Python calls is the name the sketch provides (`set_gripper`),
  and the function that runs is the one registered under it, with the
  argument Python sent (90).
- The pulse drawn on D9 after the call is the width for that argument:
  90° is 1500 µs on the 500 to 2500 µs scale, drawn to scale against the
  20 ms period. The pulse before the call is narrower.
- The reply arrow is below the request arrow and runs the other way: the
  answer comes back after the message went out.

## Facts and sources

- Chapter 3: `Bridge.provide("set_gripper", setGripper);` in the sketch,
  `Bridge.call("set_gripper", 90)` in `main.py`; "A call takes about 6 ms
  to go there and back on our board" (measured on a course board: 4 GB,
  App Lab 1.0.0, Zephyr core 1.1.0). Chapter 7's table gives the same
  "about 6 ms" for one `Bridge.call`. The figure and chapter 3 first said
  about 5 ms; both were changed on 26 November 2026 so the two chapters
  agree.
- `docs/electronics/apps/arm/sketch/sketch.ino`: `setGripper(int angle)`
  calls `gripper.write(constrain(angle, 0, 180))`; the servo is on D9
  (`SERVO_PIN 9`); `setGripper` acts at once (it does not leave a note,
  unlike the stepper commands).
- Pulse width: `write(angle)` maps 0 to 500 µs and 180 to 2500 µs, one
  pulse every 20 ms (`figs/servo_pulse`, chapter 2).

## Simplifications (say so in the chapter text if it matters)

- **Slowed down about 2000 times**: the 6 ms round trip takes about 11 s in
  the animation.
- The pulse on D9 before the call is drawn 1000 µs wide (45°). That is an
  arbitrary earlier angle, chosen so the change can be seen; the figure
  does not label it.
- The Bridge is drawn as an empty gap with two arrows. Really it is a
  serial link inside the board plus software on both sides (a router
  process on Linux, the Arduino_RouterBridge library in the sketch).
- The reply to `set_gripper` carries no value (the function returns
  nothing); it tells Python the call has finished.
- The code is set in Inter, not a monospace face, as in `figs/pwm_duty`.

## Animation

Starts before the call: the pulse on D9 is narrow, and the function, the
reply and the timing note are faint or hidden. Then, in order: the call
lights up in Python; a dot (the message) crosses the Bridge to the line
that provides `set_gripper`; that line lights up; `setGripper(90)` runs;
the pulse on D9 widens to 1500 µs, drawn scarlet while it changes; a dot (the reply) crosses back; the call
returns and "about 6 ms there and back" appears. It ends on the static
figure and holds for 2.2 s. About 15 s.

## Decisions

- The rule the chapter lands ("Python sends targets, the sketch makes
  pulses") is written as each side's role at the foot of its panel, not as
  a caption line across the figure.
- Scarlet in the static figure only for "about 6 ms there and back", the
  number the rule follows from. In the animation the message, the reply
  and the outline of whatever is active are scarlet too.
