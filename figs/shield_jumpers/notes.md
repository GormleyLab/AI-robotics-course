# shield_jumpers: the jumper caps to fit before the drivers go on

## What it is for

Electronics guide, chapter 4 (`docs/electronics/electronics-4-wiring.md`),
"Step 1: Set the jumpers". Static, web profile (552 pt).

## The claim, in one sentence

Each driver socket gets one jumper cap, on MS2, which sets quarter-step mode
(800 pulses per revolution), and two more caps on D12 and D13 give the A
socket its own STEP and DIR pins: six caps in all.

## Invariants (asserted in figure.py)

- The table of step sizes is the A4988's: full step with no cap, half with
  MS1, quarter with MS2, eighth with MS1 and MS2, sixteenth with all three.
- Pulses per revolution are 200 × the number of microsteps: 200, 400, 800,
  1600, 3200.
- The cap drawn on the socket is the arm's row of the table (MS2 only,
  quarter step, 800), and the fourth-axis caps are on D12 and D13.
- 4 sockets × 1 cap + 2 = 6 caps, the number in the chapter's parts list.

## Facts and sources

- Microstep truth table: Allegro A4988 datasheet, Table 1 (MS1, MS2, MS3 =
  L L L full; H L L half; L H L quarter; H H L eighth; H H H sixteenth). A
  cap on a pair pulls that pin HIGH; the A4988 pulls MS1 to MS3 LOW by
  itself when the pair is open.
- Where the pins are: in the designer's Fritzing part image
  (`Protoneer/Fritzing_Parts`, `CNCShield-Fritzing.png`) and keyestudio's
  photographs of its copy, the three microstep pairs sit inside each socket,
  between its two rows of holes, at the end away from the EN corner, **side
  by side and printed M0 M1 M2** from left to right. The fourth-axis block
  is a 4 × 4 grid of pins at the left of the board with rows printed X, Y,
  Z and D12 (D13 at the right of the bottom row) and the two halves printed
  A.STP and A.DIR.

## A difference from the chapter text, to resolve

Chapter 4, Step 1.1 says "From the top they connect to the driver's MS1, MS2
and MS3". In both sources above the three pairs are side by side, left to
right, not top to bottom. The figure follows the sources and says "middle
pair", which is right either way. Check the course's shield and change one
or the other.

## Simplifications and things to check (TO CONFIRM on the course's shield)

- **Not to scale**, and the capacitor that sits at the EN end of the socket
  is left out.
- That M0, M1, M2 are MS1, MS2, MS3 in that order is from the usual
  convention, not from a source read for this figure.
- Which pair of the bottom row is D12 (A.STP) and which D13 (A.DIR): the
  left two columns are under "A.STP" and the right two under "A.DIR" in the
  Fritzing image, so the left pair is D12. The drawing in the chapter of the
  rows above (X, Y, Z copy another axis) is from keyestudio's pinout.
