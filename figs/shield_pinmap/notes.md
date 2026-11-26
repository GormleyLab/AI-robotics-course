# shield_pinmap: the CNC Shield V3 and which Arduino pin each part uses

## What it is for

Electronics guide, chapter 4 (`docs/electronics/electronics-4-wiring.md`),
section "The CNC Shield V3". Static, web profile (552 pt).

## The claim, in one sentence

The shield's CNC labels (X, Y, Z, A, end stops, Abort, Hold) each map to one
part of the arm and one Arduino pin.

## Invariants (asserted in figure.py)

- The labels drawn come from one pin map, and that map equals the chapter's
  table: sockets X, Y, Z, A are joints 1 to 4 with STEP/DIR on D2/D5, D3/D6,
  D4/D7, D12/D13; EN is D8; the X end-stop pins are the servo signal (D9);
  Y and Z end stops are the joint 1 and 2 switches (D10, D11); Abort and
  Hold are the joint 3 and 4 switches (A0, A1).
- That map agrees with the shield's own wiring as recorded in
  `figkit.assets.electronics.board` (socket → STEP/DIR pins, end stop →
  pin, control pin → pin).
- No Arduino pin appears twice.

## Facts and sources

- The arm's use of each part: chapter 4's table and chapter 3's pin map.
- The shield's layout and markings (reset button top left; sockets X and Y
  above Z and A; a 4-pin motor connector to the right of each socket; the
  rows EN/GND, X.STEP/DIR ... 5V/GND; the fourth-axis jumper block; the
  12–36 V screw terminal bottom left, marked − then +; END STOPS Z+ Z− Y+ Y−
  X+ X−, then SpnEn SpnDir CoolEn Abort Hold Resume E-STOP down the right
  edge; "EN" printed at the top-left corner of each socket): the designer's
  own Fritzing part image (`Protoneer/Fritzing_Parts`,
  `CNCShield-Fritzing.png`, board marked "VER 3.00") and keyestudio's
  pinout for its copy (`keyestudio/KS0160-keyestudio-CNC-Shield-V3`,
  `docs/KS0160.md`), both on GitHub, read on 26 November 2026.
- Which Arduino pin each shield pin goes to (X/Y/Z STEP D2/D3/D4, DIR
  D5/D6/D7, EN D8, X/Y/Z limit D9/D10/D11, Abort A0, Hold A1, SpnEn D12,
  SpnDir D13): the keyestudio pinout, which matches the chapter.

## Simplifications and things to check (TO CONFIRM on the course's shield)

- **Not to scale.** Positions follow the two sources above, but sizes and
  spacings are schematic and small parts (capacitors, the fuse, the serial
  and I2C pins at the top right) are left out.
- In each end-stop and control pair the figure colours the inner pin as the
  signal and treats the edge pin as ground. That is from memory of the
  board, not from a source: check with a multimeter (the ground pins all
  connect to the screw terminal's −).
- Copies of the shield differ in small ways (label wording, M0/M1/M2 against
  MS1/MS2/MS3, which side of the terminal is +). The labels printed on the
  course's shield are what count.
- The driver sockets are drawn empty so the labels can be read.
