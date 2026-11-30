# Robot arm project

Instructions for an AI coding agent working in this folder.

This folder holds our team's apps for the robotic arm in 14:125:444 Smart Prosthetics and
Robotic Systems at Rutgers, one folder per app (`arm/`, `blink/`, ...). Each app is an
Arduino App Lab app: `app.yaml`, `sketch/sketch.ino` (C++, runs on the board's
microcontroller) and `python/main.py` (runs on the board's Linux side). The apps run on
an Arduino Uno Q connected to this computer by a USB cable.

You run on this computer. The board is reached only through `adb`, over the cable.

## Reaching the board

- Use the `adb` that Arduino App Lab installed. The course guide adds its folder to the
  PATH, so try `adb version` first. If `adb` isn't found, use its full path in App Lab's
  folder, where `<version>` is a folder such as `32.0.0`:

  | System | Path |
  |---|---|
  | macOS | `~/Library/Arduino15/packages/arduino/tools/adb/<version>/adb` |
  | Windows | `%LOCALAPPDATA%\Arduino15\packages\arduino\tools\adb\<version>\adb.exe` |
  | Linux | `~/.arduino15/packages/arduino/tools/adb/<version>/adb` |

  Don't use another copy of `adb`: two different versions stop each other's server.
- If `adb` fails with `failed to start daemon` (Codex's sandbox on Windows) or
  `Operation not permitted` (Codex's sandbox on macOS), don't work around it: stop and
  ask the student to run `adb start-server` in a terminal outside the agent (Windows), or
  to restart Codex with `-c sandbox_workspace_write.network_access=true` (macOS).
- On Windows, the commands below work in PowerShell and in Git Bash.
- The board has no internet connection. Don't try to install anything on it.
- The files in this folder are the master copy. Edit them here, never on the board, then
  copy the app to the board to run it.
- This folder is a Git repository that the team shares on GitHub. Don't commit, push or
  pull unless the student asks. Never put API keys or passwords in a committed file:
  they go in `.env`, which Git ignores.

## Commands

| To | Run |
|---|---|
| Copy an app to the board | `adb push <app> /home/arduino/ArduinoApps/` |
| Stop it, if it is running | `adb shell arduino-app-cli app stop user:<app>` |
| Build and start it (about a minute) | `adb shell arduino-app-cli app start user:<app>` |
| See what is running | `adb shell arduino-app-cli app ps` |
| Read the Python output | `adb shell arduino-app-cli app logs user:<app> --tail 50` |

To run a new version, copy it, stop the old one, then start it. Use `stop` and `start`
rather than `restart`, which sometimes gives up with `app ... is running`.

To read the sketch's `Serial` output for 10 seconds:

    adb shell "(sleep 12) | timeout 10 arduino-app-cli monitor"

`arduino-app-cli monitor` never ends on its own, and prints nothing unless its input
stays open: always run it exactly like this, with `timeout` on the board. It shows only
what the sketch prints while it is attached.

- If you delete or rename a file here, delete the old one on the board too
  (`adb shell rm ArduinoApps/<app>/<path>`): `adb push` only adds and replaces files.
- Never `adb pull` a whole app. It brings the board's `.cache` build folder with it,
  which must not be pushed back. If you pull an app, delete its `.cache` folder here.

## Safety

- The arm moves when an app that drives the motors starts. **Before you start or restart
  any app other than `blink`, stop and ask the student to confirm that the arm is clear.**
- Don't change the board's system, network, SSH or ADB settings, and don't use `sudo`.
- Don't delete apps on the board without asking.

## The hardware

- Arduino Uno Q: the microcontroller's pins are **3.3 V**. The built-in LEDs are active
  low (`LED_BUILTIN` is LED 3, red; `LOW` turns it on). There is no LED on D13.
- A CNC Shield V3 carries four A4988 stepper drivers (NEMA17 motors) and the gripper
  servo (MG996R). Pins, fixed by the shield:

  | Signal | Pin |
  |---|---|
  | J1 STEP, DIR | 2, 5 |
  | J2 STEP, DIR | 3, 6 |
  | J3 STEP, DIR | 4, 7 |
  | J4 STEP, DIR | 12, 13 |
  | ENABLE (all drivers, low = on) | 8 |
  | Servo (hardware PWM) | 9 |
  | Limit switches J1–J4 | 10, 11, A0, A1 |

- Quarter-step: 800 steps per motor revolution. Joint ratios are 8:1 (J1) and 16:1
  (J2–J4). Keep step rates at or below 4000 steps/s.
- Libraries: `AccelStepper` for the steppers, `Arduino_HardwareServo` (not `Servo`) for
  the servo, `Arduino_RouterBridge` for the Bridge between Python and the sketch.
- Bridge rules: while a move runs, the sketch's `loop()` is busy, so functions given to
  `Bridge.provide` only set a `volatile` flag that `loop()` acts on. Python sends nothing
  while the arm moves; the sketch reports the end of a move with `Bridge.notify`.
  `Bridge.call` times out after 10 s. The `arm/` app shows the pattern.

The course's electronics guide explains all of this:
https://gormleylab.github.io/AI-robotics-course/electronics/
