# limit_switch_wiring: a limit switch wired normally closed

## What it is for

Electronics guide, chapter 4 (`docs/electronics/electronics-4-wiring.md`),
"Step 5: Connect the limit switches". Static, web profile (552 pt).

## The claim, in one sentence

With COM to ground, NC to the input pin and the pin's pull-up switched on,
the pin reads LOW while the lever is free and HIGH when it is pressed, and
a wire that comes off also reads HIGH, so a broken wire stops the joint.

## Invariants (asserted in figure.py)

- The three states read LOW (lever free), HIGH (lever pressed) and HIGH (a
  wire off), from one rule: the pin is LOW only when the switch connects it
  to ground (COM joined to NC, and both wires in place); otherwise the
  pull-up makes it HIGH.
- The switch drawn in each panel is in the state the rule was given: its
  contact is on NC when the lever is free and on NO when it is pressed.
- NO has no wire in any panel.

## Facts and sources

- Chapter 4, step 5: the wiring (COM and NC, NO left empty), the pull-up
  inside the Uno Q, and the table of the three readings.
- The Uno Q's pins are 3.3 V logic, so the pull-up goes to 3.3 V (chapter 3).
- A micro switch connects COM to NC while its lever is free and COM to NO
  while it is pressed.

## Simplifications and things to check (TO CONFIRM on the course's parts)

- **Not to scale, and a schematic**: the switch is cut open to show a
  contact arm, and the Uno Q is a box with the pull-up resistor drawn
  inside it. The pull-up is a resistor inside the microcontroller that the
  sketch switches on with `INPUT_PULLUP`.
- The wires really go to a two-pin header on the shield (signal and
  ground), which passes them to the Uno Q. The shield is left out.
- **Terminal order**: drawn COM, NO, NC from the hinge end of the lever.
  That is from memory of the common roller-lever micro switch, not from the
  course's part. The letters moulded on the switch are what count; the
  chapter's continuity check finds the pair either way.
- "Input pin" stands for D10, D11, A0 or A1, depending on the joint.
- Only the signal wire is shown coming off. The ground wire coming off has
  the same result.
