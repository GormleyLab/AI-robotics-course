# a4988_pinout: the 16 pins of the A4988 driver module

## What it is for

Electronics guide, chapter 1 (`docs/electronics/electronics-1-steppers.md`),
the section that introduces the driver module before the wiring chapter.
Static, web profile (552 pt).

## The claim, in one sentence

The module's 16 pins fall into a few groups by what they do: motor power,
the two motor coils, logic power, control from the Arduino, microstep
select, and RESET with SLEEP; the trimmer sets the current limit.

## Invariants (asserted in figure.py)

- The module has 16 pins in the order printed on it: left, top to bottom,
  ENABLE, MS1, MS2, MS3, RESET, SLEEP, STEP, DIR; right, top to bottom,
  VMOT, GND, 2B, 2A, 1A, 1B, VDD, GND.
- Every pin belongs to exactly one labelled group, and each group is a
  run of neighbouring pins on one side.

## Facts and sources

- Pin order and functions: Pololu A4988 Stepper Motor Driver Carrier
  (product 1182) pinout, which the common copies follow, and the Allegro
  A4988 datasheet.
- VMOT 8 to 35 V (motor supply); VDD 3 to 5.5 V (logic supply).
- 1A and 1B are the two ends of one motor coil, 2A and 2B the ends of the
  other.
- ENABLE is active low: LOW enables the outputs, HIGH switches them off.
- MS1, MS2, MS3 select the step size (full step to sixteenth step).
- RESET floats on the carrier, so it is tied to the SLEEP pin beside it.
- STEP and DIR: see `step_pulses`.
- The trimmer potentiometer sets VREF, and with it the current limit
  (see `current_chopping`).

## Decisions and things to check

- Colours by role: the three control pins the Arduino drives (ENABLE, STEP,
  DIR) are blue; motor power is scarlet, the one to be careful with; the
  rest are grey. The trimmer is drawn in ink.
- **Trimmer position**: drawn near the bottom of the board (the DIR / GND
  end), as on the Pololu board. Copies of the module differ, so check the
  boards in the kit before the wiring chapter relies on it; it is the
  `trimmer=` argument of `figkit.assets.electronics.driver.a4988`.
- The board is drawn from above with ENABLE at the top left. The wiring
  chapter should say which way round the module goes in the CNC shield.
