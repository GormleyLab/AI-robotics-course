# microstepping: full step and quarter step

## What it is for

Electronics guide, chapter 1 (`docs/electronics/electronics-1-steppers.md`),
the microstepping section. Web profile (552 pt), with an animation
(`out/microstepping_web.mp4`).

## The claim, in one sentence

In full-step mode the two coil currents only switch sign, giving 4 rotor
positions per electrical cycle; in quarter-step mode the driver steps each
current through intermediate levels along a cosine and a sine, giving 16
positions, so each step is a quarter the size (200 → 800 steps per
revolution).

## Invariants (asserted in figure.py)

- Quarter-step currents are cos and sin of k × 22.5°, and their magnitudes
  are exactly the datasheet's levels 0, 38.27, 70.71, 92.39, 100 %.
- Full-step currents are always ±70.71 % in both coils (the quarter-step
  values at 45°, 135°, 225°, 315°).
- Each full step lasts exactly 4 quarter steps and starts at the same angle
  as the first of them; 4 × 4 = 16 levels per cycle; 200 × 4 = 800.
- The dials' rest positions are the angles the traces are drawn from.

## Facts and sources

- Allegro A4988 datasheet, Table 2 "Step Sequencing Settings" (home
  position 45°, DIR = H): phase 1 current = cos(angle), phase 2 current =
  sin(angle), as a percentage of the current limit. Quarter-step angles are
  multiples of 22.5°, with levels 100, 92.39, 70.71, 38.27, 0 %. Full-step
  positions are 45°, 135°, 225°, 315°, with both phases at 70.71 %.
- Quarter step is selected with MS1 = LOW, MS2 = HIGH, MS3 = LOW (datasheet
  Table 1); on the CNC shield that is the MS2 jumper.
- A 1.8° motor has 200 full steps per revolution, so 800 quarter steps.

## Simplifications (say so in the chapter text)

- The dials show the rotor of the simplified motor from `stepper_fullstep`,
  where one electrical cycle is one turn: 4 full steps of 90° or 16 quarter
  steps of 22.5°. In a real NEMA 17 one electrical cycle is one rotor tooth
  (7.2°), so the steps are 1.8° and 0.45°. The figure labels the dials
  "simplified motor".
- The currents are drawn as ideal staircases. The real current also has the
  chopping ripple of `current_chopping`.
- Coil A is the datasheet's phase 1 and coil B its phase 2; "+" and "−" are
  the two current directions, as in `stepper_fullstep`.
- Time runs left to right at one step per STEP pulse; the figure gives the
  two modes the same cycle width, so the quarter-step row needs 4 times as
  many pulses to cover it.

## Animation

A cursor crosses the full-step row (4 steps) while its dial snaps a quarter
turn at each step; then the quarter-step row (16 steps) while its dial moves
in steps a quarter the size. The row not in play is dimmed. It ends on the
static figure and holds for 2 s.
