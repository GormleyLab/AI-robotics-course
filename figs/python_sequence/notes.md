# python_sequence: one move, as a conversation between Python and the sketch

## What it is for

Electronics guide, chapter 7 (`docs/electronics/electronics-7-python.md`),
"Who does what". Static, web profile (552 pt).

## The claim, in one sentence

`move_to` only leaves a note and returns at once; the sketch's `loop()` then
runs the whole move, making the pulses, while Python waits and sends
nothing; when the move ends the sketch sends `move_done`, and Python
continues with the next command.

## Invariants (asserted in figure.py)

- The `move_to` call has returned before the move starts (it does not wait
  for the move).
- No arrow crosses between the lifelines while the move's bar runs: Python
  sends nothing during the move.
- Python sends exactly one thing per move, the target.
- `move_done` goes from the sketch to Python at the end of the bar, and
  Python continues only after it.

## Facts and sources

- Chapter 7, "Three rules for motors and the Bridge": a command only leaves
  a note (rule 2); `loop()` runs the move in a loop of its own (rule 1);
  "The sketch says when it is done" (rule 3): Python sends nothing during a
  move, and at the end the sketch calls `Bridge.notify("move_done", runningId)`,
  which runs `_move_done` in `main.py`.
- Why (rule 3's table, measured on a course board): every call the sketch
  answers during a move interrupts the pulse train, and one step pulse
  arrives about half a millisecond late (for example a longest gap of
  810 µs instead of 312 µs at 4000 steps/s).
- One `Bridge.call` takes about 6 ms (chapter 7, "What was measured").
- `docs/electronics/apps/arm/sketch/sketch.ino`: `moveTo()` writes
  `targetNote` and sets `targetWaiting`; `loop()` sees the note, runs
  `runMove()` and then calls `Bridge.notify("move_done", runningId)`.
- `docs/electronics/apps/arm/python/main.py`: `move_to()` calls
  `Bridge.call("move_to", *steps, _next_command())` then `wait_until_idle()`,
  which waits on an event that `_move_done` sets.

## History

The first version (26 November 2026) showed Python asking `is_moving`
every 50 ms until the answer was no. Bench tests showed each such call
delays a pulse, the app was changed to `move_done`, and the figure was
redrawn the same day. Do not bring the polling back.

## Simplifications (say so in the chapter text if it matters)

- **Not to scale.** The call takes about 6 ms and a move takes seconds.
- The command number that `move_to` sends and `move_done` returns (so a late
  "done" about an earlier move is not mistaken for this one) is left out.
- "Done" reaches Python about 11 ms after the move ends (chapter 7, "What
  was measured"); the arrow is drawn level, as all the arrows are.
- `wait_until_idle()` has a time limit, after which it does ask `is_moving`
  once and sends `stop`; that fallback is not drawn.
- The functions Python calls run in the Bridge's own thread, which
  interrupts `loop()`; the figure has one "Sketch" lifeline and shows
  `move_to` as a small activation of its own, separate from the move.
- `stop` and a new target can still be sent during a move (chapter 7 tested
  both); the figure shows the normal case, where nothing is.
- The first label is `move_to(…)`, the name both the Python function and
  the Bridge call share.

## Decisions

- Sequence-diagram conventions: lifelines down the page, a solid arrow for
  a message, a dashed arrow for a call returning, a bar for activity.
  `move_done` is a solid arrow because it is a message the sketch starts,
  not an answer.
- Scarlet for `move_done` and its caption: who says the move is over is
  the one thing to notice, and it is rule 3's heading.
- The reason (the 0.5 ms delay) sits in the empty space between the
  lifelines, where the questions would have been.
