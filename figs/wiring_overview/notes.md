# wiring_overview: every connection of the arm's electronics

## What it is for

Electronics guide, chapter 4 (`docs/electronics/electronics-4-wiring.md`),
at the end of "Step 8", as the summary of the whole chapter. Static, web
profile (552 pt wide, taller than the other figures).

## The claim, in one sentence

Everything connects to the CNC shield on top of the Uno Q: four drivers
each to its motor, four limit switches to their header pins, the servo's
signal to the X end-stop pins with its power from its own supply and the
grounds joined, and 12 V only to the screw terminal.

## Invariants (asserted in figure.py)

- Every connection drawn comes from one table, and the table is the
  chapter's: motors of joints 1 to 4 on the X, Y, Z, A connectors; limit
  switches of joints 1 to 4 on the Y end stop (D10), Z end stop (D11),
  Abort (A0) and Hold (A1); the servo's signal on the X end stop (D9).
- The 12 V supply's two wires go to the screw terminal and nowhere else.
- The servo's power wire goes to the servo supply's + and nowhere else; it
  is not on the same net as the 12 V supply.
- The grounds are joined: the servo's ground, the servo supply's − and the
  shield's ground pin are one net.
- No header on the shield has two things plugged into it.

## Facts and sources

- Chapter 4, steps 4 to 7 and its tables; chapter 3's pin map.
- The shield's layout: see `shield_pinmap/notes.md` (the designer's
  Fritzing part image and keyestudio's pinout).
- Motors: joints 1 to 3 are 48 mm NEMA 17, joint 4 a pancake NEMA 17
  (chapter 4, "Parts").
- The servo lead's order (ground, power, signal: brown, red, orange) is the
  usual one for an MG996R, as in the chapter's table for step 6.

## Simplifications and things to check (TO CONFIRM on the course's parts)

- **Not to scale, and a schematic.** Where things sit around the board is
  chosen so the wires are easy to follow, not where they are on the arm.
  The joint 1 and joint 2 switch wires cross once because the Z end-stop
  pins are above the Y pins on the board.
- Each two-wire lead ends in a small plug drawn on its header. Which of
  the two pins is signal and which is ground is not shown: for a switch it
  does not matter, and for the servo the chapter's step 6 says which.
- The Uno Q is drawn as an outline under the shield with its USB-C socket
  sticking out on the left, as it does on a classic Uno. The chapter's own
  open item says the fit of the shield on the Uno Q has not been tried.
- The micro switches are drawn with COM, NO, NC in that order (from
  memory; see `limit_switch_wiring/notes.md`), wired COM and NC.
- A motor's four wires are drawn as one grey cable.
- The jumper caps (MS2 under each driver) are hidden by the drivers; the
  D12 and D13 caps are drawn.
