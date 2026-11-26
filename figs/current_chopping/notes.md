# current_chopping: how the driver holds the coil current at its limit

## What it is for

Electronics guide, chapter 1 (`docs/electronics/electronics-1-steppers.md`),
the current limit and VREF section. Web profile (552 pt), with an animation
(`out/current_chopping_web.mp4`).

## The claim, in one sentence

The driver switches the 12 V supply onto a coil until the current reaches
the limit, switches off for a fixed time while the current decays a little,
and repeats, so the current stays just under a limit that is set by VREF:
this on/off switching is the PWM in a stepper driver.

## Invariants (asserted in figure.py)

- Every off-interval is the same length (fixed off-time).
- The current never exceeds the limit, and each on-interval ends exactly
  when the current reaches it.
- The switching track's edges are the peaks and valleys of the current
  trace: the two tracks are one simulation, not two drawings.
- The ripple is small (under 15 % of the limit).

## Facts and sources

- Allegro A4988 datasheet, "Internal PWM Current Control": each full bridge
  is controlled by a fixed off-time PWM current control circuit that limits
  the load current to a desired value, ITRIP. A diagonal pair of output
  transistors is enabled and current flows through the winding and the
  sense resistor; when the sense voltage equals the reference, the
  comparator resets the PWM latch, which turns the source drivers off for
  the fixed off-time, during which the current recirculates and decays.
- The limit is set by the voltage on the REF pin: ITripMAX = VREF / (8 × RS)
  (datasheet). On the carrier module VREF is set with the trimmer.
- The course powers the motors from 12 V (VMOT range 8 to 35 V).

## Simplifications (say so in the chapter text)

- Qualitative: the time axis has no numbers and the ripple is drawn large.
  On a real driver the off-time is tens of microseconds and the ripple is a
  small fraction of the limit.
- The current is drawn decaying slowly during the off-time. The A4988 also
  has fast and mixed decay modes, which the chapter does not need.
- One coil at one step is shown, holding still. At each new step the limit
  itself changes (see `microstepping`).
- The trace is a first-order (resistor + inductor) coil model with made-up
  constants, chosen so the rise and the sawtooth are easy to see.

## Animation

The current trace and the switching track draw left to right together
behind a cursor: the long first rise with the output on, then the sawtooth
under the limit line as the output switches. The "fixed off-time" bracket
appears once the trace has passed it. It ends on the static figure and
holds for 2 s.
