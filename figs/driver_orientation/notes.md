# driver_orientation: which way round a driver goes in its socket

## What it is for

Electronics guide, chapter 4 (`docs/electronics/electronics-4-wiring.md`),
"Step 2: Fit the shield and the drivers". Static, web profile (552 pt).

## The claim, in one sentence

A driver is the right way round when its EN (ENABLE) pin goes into the
socket hole printed EN; turned half a turn, its logic pins sit on the 12 V
holes and it is destroyed when the supply is switched on.

## Invariants (asserted in figure.py)

- Right way: every one of the driver's 16 pins is over the socket hole of
  the same name, so ENABLE is over the hole printed EN.
- Turned round: ENABLE is at the opposite corner, over the logic-ground
  hole, and the pin over the 12 V (VMOT) hole is DIR, a logic pin.

## Facts and sources

- The driver's pin order: `a4988_pinout` (Pololu A4988 carrier).
- "EN" is printed at one corner of each socket, and all four sockets face
  the same way: the designer's Fritzing part image
  (`Protoneer/Fritzing_Parts`, `CNCShield-Fritzing.png`), where EN is at
  the top-left corner of the socket with the board's reset button top left,
  and the drivers sit with their trimmers at the opposite end.
- A socket's holes carry the same signals as the driver's pins, so the hole
  opposite EN is VMOT, the 12 V motor supply.
- The consequence of fitting it turned round: chapter 4's caution ("connects
  12 V to its logic pins. It is destroyed the moment the supply is switched
  on, and it can take the Uno Q with it").

## Simplifications and things to check (TO CONFIRM on the course's parts)

- **Not to scale.** The driver is drawn above its socket, both seen from
  above, with the driver's pin names beside its pads. On the real driver
  the names are printed on the underside.
- The driver's trimmer is drawn at the end away from EN, as on the Pololu
  board and in the Fritzing image. Copies differ, which is why the chapter
  says to go by the EN pin, not the trimmer.
- "12 V" beside the socket's top-right hole is a teaching label; it is not
  printed on the shield.
- The other mistake in the chapter's caution, a driver shifted along by one
  pin, is not drawn.
