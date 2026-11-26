# stepper_fullstep: how a stepper motor turns

## What it is for

Electronics guide, chapter 1 (`docs/electronics/electronics-1-steppers.md`),
the first figure: what is inside a stepper and why switching two coils makes
it turn in fixed steps. Web profile (552 pt), with an animation
(`out/stepper_fullstep_web.mp4`) that the site plays in place of the PNG.

## The claim, in one sentence

A stepper has two coils (phases A and B); the driver keeps both on and
reverses the current in one of them at each step, and the rotor moves one
step each time to stay between the two north poles.

## Invariants (asserted in figure.py)

- The sequence is (A+, B+) → (A−, B+) → (A−, B−) → (A+, B−) and repeats;
  both coils are on in every state.
- Each step, including the one from the last state back to the first,
  reverses exactly one coil and moves the rest position by one quarter turn
  in the same direction.
- 50 rotor teeth × 4 full steps per tooth = 200 steps per revolution, so
  one full step is 360° / 200 = 1.8°.

## Facts and sources

- Full-step mode of the A4988 energises both phases at every step, at
  70.71 % of the current limit, at electrical angles 45°, 135°, 225°, 315°
  (Allegro A4988 datasheet, Table 2, "Step Sequencing Settings"; the home
  position is 45°). With phase 1 = A and phase 2 = B the signs are
  (+, +), (−, +), (−, −), (+, −).
- A NEMA 17 hybrid stepper has 50 rotor teeth and 200 full steps per
  revolution (1.8° per step). One electrical cycle (the four states) moves
  the rotor one tooth pitch, 7.2°.

## Simplifications (say so in the chapter text)

- The motor drawn is the textbook one: four stator poles and a bar magnet
  as the rotor, so one full step is 90° and the four states make one turn.
  The figure says this in words. A real hybrid stepper has more stator
  poles, with small teeth, and a 50-tooth rotor.
- "A+" means current in one direction through coil A, "A−" the other. Which
  pole becomes north for "+" is a drawing convention (pole A is north for
  A+); it depends on how the coil is wound.
- North is scarlet and south is blue on both the stator poles and the rotor;
  the rotor's south end is pulled toward the stator's north poles.
- Which way the rotor turns for this sequence depends on the wiring; the
  drawing turns clockwise.

## Animation

Steps through the four states twice (8 steps), about one a second: the coil
that reverses changes colour, then the rotor snaps a quarter turn, and the
outline in the strip moves to the active state. It ends on state 1, the
static figure, and holds for 2 s.
