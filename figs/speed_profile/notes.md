# speed_profile: a move with acceleration, as speed and as pulses

## What it is for

Electronics guide, chapter 6 (`docs/electronics/electronics-6-programming.md`),
step 15, "Accelerate with AccelStepper". Web profile (552 pt), with an
animation (`out/speed_profile_web.mp4`).

## The claim, in one sentence

In a move with acceleration the speed ramps up at the rate given to
`setAcceleration`, holds the top speed given to `setMaxSpeed`, and ramps
down again; the STEP pulses are the same move seen as pulses (far apart
when slow, closest together at top speed), and the area under the speed
curve is the distance moved, the number of steps.

## Invariants (asserted in figure.py)

- The pulse times come from the speed curve: with distance(t) the area
  under the drawn curve up to time t, the k-th pulse rises exactly when
  distance(t) = k, for k = 1 to 32.
- The area under the whole curve is the number of pulses drawn (32).
- The ramps have equal and opposite slopes (one acceleration for speeding
  up and slowing down), and the two ramps and the top-speed stretch hold 8,
  16 and 8 pulses.
- The gaps between pulses shrink through the ramp up, are all equal at top
  speed (1 / top speed) and grow through the ramp down.
- Every pulse has the same width, less than half the smallest gap.
- The count the animation shows at any moment is the number of pulses
  already drawn; the last count is the number of pulses in the figure.

## Facts and sources

- AccelStepper (Mike McCauley), as used in `docs/electronics/apps/stepper-accel/`
  and described in chapter 6: `setMaxSpeed(s)` is the top speed in steps per
  second, `setAcceleration(a)` the acceleration in steps per second, per
  second, used for both speeding up and slowing down; the library works out
  when each pulse is due.
- Kinematics: speed is the rate of steps, so distance is the integral of
  speed. With constant acceleration a from rest, distance = a t² / 2.
- Chapter 6, "Choosing speed and acceleration": a move long enough holds
  top speed in the middle ("as in the animation"); the chapter's own
  3200-step example reaches top speed exactly half-way and has no flat
  part, and a shorter move never reaches top speed. The figure shows the
  general, long-move case.

## Simplifications (say so in the chapter text if it matters)

- **Generic units.** No numbers on the axes. The profile drawn has top
  speed 4, ramps of 4 time units and 4 units at top speed, which gives 32
  steps, few enough to see each pulse. A real move has thousands.
- **Ideal pulse times.** Pulse k is placed where the ideal distance reaches
  k, so the first pulse comes a little after the start and the last one
  exactly at the end. AccelStepper's real timing differs in detail (it
  steps at once at the start of a move and computes each interval from the
  previous one with an approximation), but the pattern is the same.
- Pulses are drawn wide enough to see; the real ones are 5 µs
  (`setMinPulseWidth(5)`), far narrower than any gap.
- The animation plays the move at an arbitrary speed (11 s for the sweep).

## Animation

The speed curve is there from the start as a thin grey plan. A cursor
sweeps left to right at constant speed: behind it the curve turns blue, the
area under it fills, and each STEP pulse appears as the cursor passes its
rising edge. A dot rides the curve at the cursor, and the count inside the
area ("n steps") goes up by one at each pulse, so the area so far and the
pulses so far can be seen to agree. It ends on the static figure (32 steps)
and holds for 2.4 s.

## Decisions

- Rising edges are scarlet, as in `step_pulses` (chapter 1), where "each
  rising edge = one step" was introduced.
- `setMaxSpeed` sits on the flat top and `setAcceleration` beside the ramp,
  written as the function names so they match the sketch.
- The speed curve is drawn here rather than with `timing.analog`, because it
  needs a filled area and its own reveal window.
