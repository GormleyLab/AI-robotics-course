# ssh_network: logging in to the board over the network

## What it is for

Electronics guide, chapter 8 (`docs/electronics/electronics-8-ssh.md`),
section "Logging in over Wi-Fi" (the USB login in step 21 is the main
route; this figure shows the Wi-Fi alternative). Static, web profile (552 pt).

## The claim, in one sentence

With your laptop and the Uno Q joined to the same Wi-Fi network, the
command `ssh arduino@<boardname>.local` in the laptop's terminal logs you in
to the board's Linux side, where `arduino-app-cli` and your apps are; a USB
cable and `adb shell` reach the same place without a network.

## Invariants (asserted in figure.py)

- The command drawn is `ssh <user>@<host>` with user `arduino` and host
  `<boardname>.local`, and the prompt on the second line names the same
  user and board.
- The laptop and the board are joined to one and the same network node:
  the network path is laptop → network → board.
- The USB path joins the laptop and the board directly and does not pass
  through the network.
- Both paths end at the board's Linux side.

## Facts and sources

- Chapter 8, step 21: `ssh arduino@<boardname>.local`; `arduino` is the
  user on the board, `<boardname>.local` its address on the local network;
  after logging in the prompt is `arduino@<boardname>:~$`. "Your computer
  and the board are on the same network."
- Chapter 8, "If the name doesn't work": `adb shell` works over the USB
  cable, so it needs no network (Arduino's ADB guide).
- Chapter 8, steps 22 and 23: `arduino-app-cli` runs on the board; apps are
  in `/home/arduino/ArduinoApps/`.
- `<boardname>` is a literal placeholder, as in the chapter: each team
  types its own board's name.

## Simplifications

- The network is drawn as one Wi-Fi router. A classroom network may have
  several access points; what matters is that both are on the same network
  (guest networks often keep devices apart: chapter 8, troubleshooting).
- The laptop could also be on that network by cable; the chapter says
  Wi-Fi, and so does the figure.
- The board's microcontroller is not drawn: SSH reaches the Linux side.
- The IP-address fallback and SSH keys are left to the text.

## Decisions

- The terminal is a dark-blue screen with white text, the one place in the
  set where text is reversed, so it reads as a terminal at a glance.
- Scarlet for "the same Wi-Fi network": it is the condition that most often
  fails.
- The USB alternative is grey and dashed, below the main path.
- There is no Wi-Fi or router icon in figkit's Lucide subset and this task
  may not add one, so the router is a small helper in `figure.py`
  (`router()`): a box, two antennas and two arcs.
