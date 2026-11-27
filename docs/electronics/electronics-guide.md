# Electronics and programming guide

**14:125:444 Smart Prosthetics and Robotic Systems** — Dr. Adam Gormley

How the arm's motors work, how to wire them to the Arduino Uno Q, and how to program them
from a sketch, from Python and from the command line. It follows on from the
[assembly guide](../../CAD/docs/assembly-guide.md), which builds the arm itself.

> **Draft status.** The code in this guide was compiled and run on a course Arduino Uno Q
> with nothing attached to it, and the facts were checked against the manufacturers'
> documents. It has **not** yet been tested on a wired arm with motors. Anything that
> still needs a bench check is marked **TO CONFIRM**, and each chapter ends with a list
> of its open items.

**Contents**

1. [Stepper motors and the A4988 driver](electronics-1-steppers.md): how a stepper moves, and what STEP and DIR do
2. [Servo motors and PWM](electronics-2-servos.md): how the gripper servo is commanded
3. [The Arduino Uno Q](electronics-3-uno-q.md): two processors, 3.3 V pins, and the pin map
4. [Wiring the arm](electronics-4-wiring.md): Steps 1–8, the CNC shield, drivers, motors, switches and servo
5. [App Lab: set up and first app](electronics-5-app-lab.md): Steps 9–13, install, set up the board, blink an LED
6. [Programming the motors](electronics-6-programming.md): Steps 14–17, pulses, acceleration, homing, the servo
7. [Python control with the Bridge](electronics-7-python.md): Steps 18–20, the arm app
8. [SSH and the command line](electronics-8-ssh.md): Steps 21–24, log in over USB and run apps from a terminal
9. [Working from your laptop](electronics-9-laptop.md): Steps 25–32, edit in any editor, copy over USB, share with Git and GitHub, install Claude Code or Codex and let it run the loop

---

## Before you start

### How the pieces fit together

![The whole control system: on the Arduino Uno Q, Python on the Linux side sends targets over the Bridge to the sketch on the microcontroller; the sketch sends STEP and DIR to the four A4988 drivers on the CNC shield, which turn the four stepper motors, and a pulse-width signal to the gripper servo; four limit switches report back to the sketch; a 12 V supply feeds the drivers and a 5 to 6 V supply feeds the servo](../../figs/system_overview/out/system_overview_web.png)

| Part | What it does | Chapter |
|---|---|---|
| **Stepper motors** (4) | Turn the joints, one small step per pulse | [1](electronics-1-steppers.md) |
| **A4988 drivers** (4) | Switch 12 V onto the motor coils when told to step | [1](electronics-1-steppers.md) |
| **Servo** (1) | Opens and closes the gripper | [2](electronics-2-servos.md) |
| **Arduino Uno Q** | Runs the sketch that makes the pulses, and the Python that decides where to go | [3](electronics-3-uno-q.md) |
| **CNC Shield V3** | Plugs onto the Uno Q and holds the four drivers | [4](electronics-4-wiring.md) |
| **Limit switches** (4) | Give each joint a known zero position | [4](electronics-4-wiring.md), [6](electronics-6-programming.md) |

Chapters 1 to 3 explain how things work and have nothing to build. Chapters 4 to 8 are
procedures, with numbered steps that run through the whole guide.

### Safety

Nothing in this guide uses a dangerous voltage, but several parts are easy to destroy and
the arm can pinch.

- **Switch the 12 V supply off before plugging in or unplugging a motor.** Doing it with
  the power on can destroy the driver.
- **12 V goes only to the CNC shield's screw terminal.** Never to the Uno Q or the servo.
- **The Uno Q's pins are 3.3 V.** Never connect 5 V to an analog pin or to D3.
- **Keep clear of the arm while the 12 V supply is on.** A program can move any joint at
  any time.
- **Know where the 12 V switch is** before you run a program that moves the arm.

### Parts and tools

Per arm. Quantities and suppliers are in [`inventory.md`](../../inventory.md), section 4.

| Part | Qty |
|---|---|
| Arduino Uno Q, with USB-C cable | 1 |
| CNC Shield V3 | 1 |
| A4988 stepper driver with heat sink | 4 |
| NEMA 17 stepper, 48 mm, 2 A (joints 1 to 3) | 3 |
| NEMA 17 pancake stepper, 1 A (joint 4) | 1 |
| MG996R servo | 1 |
| Roller-lever micro switch | 4 |
| 12 V supply for the motors | 1 |
| 5 to 6 V supply for the servo | 1 |

**Tools:** a multimeter, a small screwdriver for the driver trimmers, and a laptop with
[Arduino App Lab](https://www.arduino.cc/en/software/) installed.

### The pin map

Every program in the guide uses the same pins. The CNC shield fixes most of them.

| Signal | Arduino pin | CNC shield |
|---|---|---|
| Joint 1 (waist) STEP, DIR | D2, D5 | X socket |
| Joint 2 (shoulder) STEP, DIR | D3, D6 | Y socket |
| Joint 3 (elbow) STEP, DIR | D4, D7 | Z socket |
| Joint 4 (wrist) STEP, DIR | D12, D13 | A socket |
| Enable, all drivers (low = on) | D8 | EN |
| Gripper servo signal | D9 | X endstop pins |
| Limit switches, joints 1 to 4 | D10, D11, A0, A1 | Y and Z endstop pins, Abort, Hold |

The drivers are set to **quarter-step**, so one motor revolution is **800 pulses**.

### The board login

Every Uno Q in the course has the same login. You need it for SSH, for App Lab's network
mode, and for the Linux desktop in SBC mode.

| | |
|---|---|
| Username | `arduino` |
| Password | `iloverobots` |

If you set up a new board, give it this password
([Chapter 5, Step 10](electronics-5-app-lab.md#step-10-connect-and-set-up-the-board)), so
that any teammate or TA can log in to any board.

### The example apps

Every program in the guide is in [`docs/electronics/apps/`](apps/), as a complete App Lab
app that you can copy to the board ([Chapter 8, Step 23](electronics-8-ssh.md#step-23-edit-and-copy-files)).

| App | Chapter | What it shows |
|---|---|---|
| `blink` | 5 | The edit, run, watch cycle |
| `stepper-pulses` | 6 | STEP pulses made by hand |
| `stepper-accel` | 6 | Acceleration with AccelStepper |
| `homing` | 6 | Finding zero with a limit switch |
| `gripper-servo` | 6 | The servo |
| `arm` | 7 | All four joints and the gripper, commanded from Python |

### If you have used an Arduino before

The Uno Q looks like a classic Arduino Uno and takes the same shields, but much of what
online tutorials say about the Uno doesn't apply to it. The differences are listed in
[Chapter 3](electronics-3-uno-q.md#things-that-differ-from-a-classic-uno). The ones that
catch people out:

- The pins are **3.3 V**, not 5 V.
- The built-in LEDs turn **on** when their pin is **low**.
- It is programmed with **App Lab**, not the Arduino IDE.
- The servo library is **Arduino_HardwareServo**, not `Servo`.

### Windows, macOS and Linux

The guide works from Windows, macOS and Linux laptops. Where the commands differ, the
course website shows a **Show commands for** switch at the top of the page: pick your
system, and the page shows only its commands. On Windows, type the commands in
**PowerShell**, which opens in the **Terminal** app, not in the older Command Prompt.
Commands that are the same everywhere, such as `adb` and `git`, are shown once.

### Arduino's documentation

This guide covers what the course's arm needs. Arduino's own pages go further, and each
chapter lists the ones it relies on under **Sources**. The ones worth knowing:

| Page | What's in it |
|---|---|
| [UNO Q user manual](https://docs.arduino.cc/tutorials/uno-q/user-manual/) | The board: its two processors, pins, power, LEDs and the Bridge |
| [App Lab setup](https://docs.arduino.cc/software/app-lab/setup/overview/) | Installing App Lab on Windows, macOS or Linux, and running it on the board itself |
| [Configure your board](https://docs.arduino.cc/software/app-lab/configure/config/) | The first-time setup questions and system updates |
| [Using App Lab](https://docs.arduino.cc/software/app-lab/getting-started/quickstart/) | A tour of App Lab: running, copying and changing an app |
| [Develop Apps](https://docs.arduino.cc/software/app-lab/apps/develop-apps/) | An app's files, the editor, the Python side, libraries and Bricks |
| [Getting started with the Bridge](https://docs.arduino.cc/software/app-lab/bridge/get-started-with-bridge/) | How Python and the sketch call each other |
| [Arduino App CLI](https://docs.arduino.cc/software/app-lab/cli/cli/) and its [command reference](https://docs.arduino.cc/software/app-lab/cli/commands/) | Running apps from the board's command line |
| [SSH](https://docs.arduino.cc/tutorials/uno-q/ssh/) and [ADB](https://docs.arduino.cc/tutorials/uno-q/adb/) | Logging in to the board from your computer |
| [Agentic AI Development on UNO Q](https://docs.arduino.cc/tutorials/uno-q/ai-coding-agents/) | Using AI coding agents with the board |

Arduino changes these pages as App Lab is updated. Where they and this guide disagree,
the guide describes what was tested on a course board; tell a TA about the difference.
