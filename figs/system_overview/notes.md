# system_overview: the whole control chain

## What it is for

Electronics guide, overview page (`docs/electronics/electronics-guide.md`),
"How the pieces fit together". Static, web profile (552 pt).

## The claim, in one sentence

Python on the Uno Q's Linux side decides where the arm goes and sends that
over the Bridge to the sketch on the microcontroller, which makes the
signals: STEP and DIR to the four A4988 drivers on the CNC shield, which
turn the four stepper motors, and a pulse whose width sets the gripper
servo's angle; four limit switches report back to the sketch.

## Invariants (asserted in figure.py)

- Signals form one chain: every actuator (the motors, the servo) is reached
  from Python by following signal arrows, and every path from Python passes
  through the Bridge and the sketch. Python never drives hardware directly.
- The limit switches feed the sketch and nothing else.
- The 12 V supply feeds only the CNC shield; the 5–6 V supply feeds only
  the servo. Neither supply has an arrow into the Uno Q.
- The counts agree: 4 drivers, 4 motors, 4 limit switches, joints 1–4.

## Facts and sources

- `docs/electronics/electronics-guide.md` (parts table, pin map, safety) and
  `electronics-3-uno-q.md` ("Two computers on one board", "The Bridge"):
  the sketch makes the STEP pulses and the servo signal and reads the limit
  switches; the Python script decides where the arm should go.
- `electronics-4-wiring.md`: the CNC Shield V3 holds four A4988 drivers;
  12 V goes only to the shield's screw terminal; the servo has its own
  5 to 6 V supply (red wire to that supply only).
- `docs/electronics/apps/arm/sketch/sketch.ino`: four joints, STEP and DIR
  pins per joint, four limit pins, the servo on D9.
- Servo signal: the pulse's width sets the angle (chapter 2,
  `figs/servo_pulse`).

## Simplifications

- **Signal flow, not wiring.** No pins, no grounds, no enable line (D8), and
  the fact that the shield plugs onto the Uno Q is not shown. The wiring
  figure is chapter 4's.
- The Bridge arrow points one way, the way commands go. Answers (for
  example to `is_moving`) come back the same way; `figs/bridge_call` and
  `figs/python_sequence` show that.
- The Uno Q's own power (USB-C) is left out; `figs/uno_q_architecture`
  shows it.
- The arrow from the shield to the motors is the coil current the drivers
  switch; it is unlabelled.

## Decisions

- Blue (primary) for the signal chain, grey (muted) for power, so the two
  supplies read as a separate layer. No scarlet: nothing here is the one
  thing to watch.
- STEP and DIR are two arrows, named above and below, because they are two
  signals (and one label for both did not fit beside the board outline).
- The Bridge is a named arrow, not a block: it is a link, and a third block
  left no room for the drivers and motors on the same row.
- The sketch block is tall because everything outside the board connects
  to it: three rows of hardware on its right.
- Wording follows the brief: "decides where to go", "makes the pulses".
