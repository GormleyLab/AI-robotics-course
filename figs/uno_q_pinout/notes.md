# uno_q_pinout: the Uno Q's header pins and what the arm uses them for

## What it is for

Electronics guide, chapter 3 (`docs/electronics/electronics-3-uno-q.md`),
section "The pins". Static, web profile (552 pt).

## The claim, in one sentence

The Uno Q has the classic Uno's two header rows; the arm uses fourteen of
those pins, every pin is 3.3 V logic, and D3 and A0 to A5 must never see
more than 3.3 V.

## Invariants (asserted in figure.py)

- The headers drawn are the datasheet's: 18 pins on the digital header and
  14 on the power and analog header, in pin order.
- Every pin in the arm's pin map exists on the drawn headers, and no pin is
  used for two jobs.
- The pins marked "~" are exactly D3, D5, D6, D9, D10, D11, and the servo's
  pin (D9) is one of them.
- The pins carrying the 3.3 V warning are exactly D3 and A0 to A5.

## Facts and sources

- Pin order and which edge each header is on: Arduino UNO Q datasheet
  (ABX00162), sections "JDIGITAL - Pin Map" and "JANALOG - Pin Map", and the
  official full pinout drawing (`ABX00162-full-pinout.pdf`), both from the
  `arduino/docs-content` repository,
  `content/hardware/uno/boards/uno-q/`. Read on 26 November 2026.
  - JDIGITAL, pin 1 to 18: D0, D1, D2, ~D3, D4, ~D5, ~D6, D7, D8, ~D9, ~D10,
    ~D11, D12, D13, GND, AREF, D20 (SDA), D21 (SCL).
  - JANALOG, pin 1 to 14: BOOT, IOREF, RESET, +3V3, +5V, GND, GND, VIN, A0,
    A1, A2, A3, A4, A5.
  - With the USB-C socket at the top, the digital header is on the right
    edge with D21 at the top and D0 at the bottom, and a gap between D8 and
    D7; the other header is on the left edge with A5 opposite D0.
- PWM pins and the D3 warning: the same datasheet ("~D3 (PB0) ... is
  3.6 V-tolerant, it is not 5 V-tolerant in any mode"; analog pins "must not
  exceed VDD + 0.3 V" when used as analog inputs).
- The arm's pin map: chapter 3, "The pins the arm uses".

## Simplifications and things to check

- **Not to scale.** The headers are stretched along the board so each pin
  has room for its name; the board's width, the USB-C socket and the gaps
  are schematic. The pin order and the sides are the real ones.
- The power header's first pin is BOOT on the Uno Q (the classic Uno leaves
  that position unconnected). The chapter does not mention it; it is drawn
  because it is on the board.
- Arduino's pinout drawing carries a narrower warning ("All MCU GPIOs are
  3.3 V logic and 5 V tolerant, except A0 and A1"). The datasheet text is
  stricter (D3, and A0 to A5 in analog use), and the chapter follows the
  datasheet. So does the figure.
- Only the two shield headers are drawn. The board's other connectors (the
  SPI header, Qwiic, the large connectors underneath) are left out.
