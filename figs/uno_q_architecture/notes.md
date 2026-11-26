# uno_q_architecture: two processors on one board

## What it is for

Electronics guide, chapter 3 (`docs/electronics/electronics-3-uno-q.md`),
"Two computers on one board". Static, web profile (552 pt).

## The claim, in one sentence

The Arduino Uno Q is two computers on one board: a microprocessor that runs
Linux (Python, the camera, AI models, Wi-Fi) and a microcontroller that runs
the sketch (exact timing, the header pins), joined by the Bridge; the header
pins belong to the microcontroller alone.

## Invariants (asserted in figure.py)

- Every header pin drawn is connected to the microcontroller block, and
  none to the microprocessor block.
- The Bridge is the only connection between the two blocks.
- USB-C power enters at the board's edge, not at either block (it powers
  the whole board).
- Each block names one chip and one thing it runs.

## Facts and sources

- Chapter 3's table (from Arduino's UNO Q user manual and datasheet):
  microprocessor Qualcomm QRB2210, runs Debian Linux, good at Python,
  cameras, AI models, Wi-Fi, files; microcontroller STM32U585, runs the
  Arduino sketch, good at exact timing and reading and driving pins.
- "The header pins on the board, the ones the CNC shield plugs into, all
  belong to the microcontroller." (chapter 3)
- "The two processors are connected by a serial link inside the board. A
  piece of software called the Bridge uses that link so one side can call a
  function on the other side." (chapter 3)
- Power: USB-C, 5 V, is the normal way (chapter 3, "Powering the board").

## Simplifications

- **The strip of pads stands for the headers; the number of pads drawn is
  not the pin count**, and the real headers run along both long edges of the
  board. The pin map is `figs/uno_q_pinout`.
- The other power inputs (5V pin, VIN), the LEDs, the LED matrix and the
  microprocessor's own connectors on the underside are left out.
- The Bridge is drawn as one double-headed arrow: calls go one way and
  answers come back (`figs/bridge_call`).

## Decisions

- Scarlet for the header pins and their links: which processor owns the
  pins is the fact students most often get wrong, and it is why the sketch,
  not Python, makes the pulses.
- Power is grey, as in `system_overview`.
- A solid outline here (the board as an object, with pins on its edge);
  the other figures use a dashed outline for "inside the Uno Q".
