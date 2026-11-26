# app_structure: what is in an App Lab app

## What it is for

Electronics guide, chapter 5 (`docs/electronics/electronics-5-app-lab.md`),
"What App Lab is". Static, web profile (552 pt).

## The claim, in one sentence

An App Lab app is a folder on the board with two programs in it:
`python/main.py`, which runs on Linux, and `sketch/sketch.ino`, which runs
on the microcontroller, plus two small settings files.

## Invariants (asserted in figure.py)

- The tree drawn is exactly the files of the `blink` example app in this
  repository (`docs/electronics/apps/blink/`), checked against the folder
  when it is present.
- Exactly two files run somewhere: `python/main.py` on Linux and
  `sketch/sketch.ino` on the microcontroller. The two `.yaml` files run
  nowhere.

## Facts and sources

- Chapter 5's table: `sketch/sketch.ino` runs on the microcontroller;
  `sketch/sketch.yaml` lists the sketch's libraries (App Lab writes it);
  `python/main.py` runs on Linux; `app.yaml` holds the app's name and icon
  (App Lab writes it).
- "Your apps are stored on the board, in `/home/arduino/ArduinoApps/`, not
  on your laptop." (chapter 5; the same tree is listed in chapter 8,
  step 23, from a course board.)
- `docs/electronics/apps/blink/app.yaml` also has a description and other
  fields; the figure names the two a student will recognise.

## Decisions

- Drawn as a file tree, the way a terminal's `tree` or a file browser shows
  it, hanging from the folder on the board that holds every app.
- The two programs are blue and bold with arrows to where they run; the
  settings files are plain with a grey note. No scarlet.
- Monospace is not used: the house style sets code in Inter
  (`figs/pwm_duty`).
