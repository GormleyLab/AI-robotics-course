# Chapter 6: Programming the motors

**14:125:444 Smart Prosthetics and Robotic Systems** — Dr. Adam Gormley

[← Chapter 5: App Lab: set up and first app](electronics-5-app-lab.md) · [Electronics guide](electronics-guide.md) · [Chapter 7: Python control with the Bridge →](electronics-7-python.md)

---

This chapter makes the motors move with four short sketches. Each one adds one idea:
sending pulses yourself, accelerating smoothly, finding zero with a limit switch, and
moving the servo. They are the building blocks of the full arm program in
[Chapter 7](electronics-7-python.md).

Every sketch here is a complete App Lab app in
[`docs/electronics/apps/`](apps/). For each one, create a new app
([Chapter 5, Step 11](electronics-5-app-lab.md#step-11-create-the-blink-app)), paste the
sketch in, and run it.

> **TO CONFIRM:** every sketch in this chapter compiles and runs on a course Uno Q, and
> its pulse timing was measured in software. None has been run with motors attached yet.
> Directions, speeds and current limits may need adjusting on the real arm.

> **Caution:** A program can drive a joint into its end stop. Until a joint has been
> homed, keep one hand near the 12 V switch, start with small slow moves, and stand clear
> of the arm.

## The pins

Every sketch uses the same pin names, from the pin map in
[Chapter 3](electronics-3-uno-q.md#the-pins-the-arm-uses). The examples here drive
**joint 1** (the X socket). To try another joint, change the two pin numbers.

| Name | Pin | |
|---|---|---|
| `STEP_PIN` | 2 | Joint 1 STEP |
| `DIR_PIN` | 5 | Joint 1 DIR |
| `ENABLE_PIN` | 8 | All drivers, **low = on** |
| `SERVO_PIN` | 9 | Gripper |
| `LIMIT_PIN` | 10 | Joint 1 limit switch |

All four drivers share `ENABLE_PIN`. When a sketch sets it low, all four motors are
powered and hold their positions, not only the one being stepped.

## Step 14: Turn a motor by sending pulses

**App:** `stepper-pulses`. No library.

The simplest way to turn a stepper is to make the STEP pulses yourself: set the pin high,
wait, set it low, wait, and repeat.

<!-- code: apps/stepper-pulses/sketch/sketch.ino -->
```cpp
/*
 * stepper-pulses: turn one stepper with no library.
 * Smart Prosthetics and Robotic Systems (14:125:444)
 *
 * Each rising edge on STEP moves the motor one microstep. The time between
 * pulses sets the speed. DIR sets the direction.
 * Driver: A4988 in the X socket of the CNC Shield V3, MS2 jumper fitted
 * (quarter-step), so one motor revolution is 800 pulses.
 */

#define STEP_PIN   2     // X socket STEP
#define DIR_PIN    5     // X socket DIR
#define ENABLE_PIN 8     // all drivers: LOW = on, HIGH = off

#define STEPS_PER_REV 800   // 200 full steps x 4 microsteps

// Send `steps` pulses, one every `periodUs` microseconds.
void turn(long steps, unsigned long periodUs) {
  for (long i = 0; i < steps; i++) {
    digitalWrite(STEP_PIN, HIGH);         // rising edge: the motor steps here
    delayMicroseconds(periodUs / 2);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(periodUs / 2);
  }
}

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  pinMode(ENABLE_PIN, OUTPUT);
  digitalWrite(ENABLE_PIN, LOW);          // switch the drivers on
}

void loop() {
  digitalWrite(DIR_PIN, HIGH);            // one way
  turn(STEPS_PER_REV, 2500);              // 400 pulses/s: one revolution in 2 s
  delay(1000);

  digitalWrite(DIR_PIN, LOW);             // the other way
  turn(STEPS_PER_REV, 1250);              // 800 pulses/s: one revolution in 1 s
  delay(1000);
}
```

1. Create a new app called `stepper-pulses` and paste this sketch into `sketch.ino`.
2. Check that the arm is free to move and switch on the 12 V supply.
3. Click **Run**.

**Check:** the joint 1 motor turns one revolution in 2 seconds, pauses, and turns one
revolution back in 1 second. Because of the 8:1 belt, the waist itself turns by an eighth
of a turn (45°) each way.

What to notice in the code:

- **The period sets the speed.** `turn(800, 2500)` sends a pulse every 2500 µs. That is
  400 pulses a second, or 400 / 800 = 0.5 motor revolutions a second.
- **`delayMicroseconds`** waits for a number of millionths of a second. On the Uno Q it
  is accurate to better than 1 % from 100 µs upwards.
- **The motor starts and stops instantly.** It goes from standing still to full speed in
  one step. At low speed the motor copes. At high speed it can't: the rotor is not able
  to jump from rest to a fast pulse rate, so it stalls and whines instead of turning.
  That is the problem the next step solves.

## Step 15: Accelerate with AccelStepper

**App:** `stepper-accel`. Library: **AccelStepper**.

A motor can run much faster if it is brought up to speed gradually. The **AccelStepper**
library does this. You give it a top speed and an acceleration, and it works out when
each pulse is due: slow at the start of a move, fastest in the middle, slow again at the
end.

![Animation of a move with acceleration: the speed rises along a ramp, holds, and falls again, while the STEP pulses below bunch together as the motor speeds up and spread out as it slows](../../figs/speed_profile/out/speed_profile_web.png)

1. Create a new app called `stepper-accel`.
2. Add the library: click **Add sketch library**, search for `AccelStepper`, and click
   **Install** ([Chapter 5](electronics-5-app-lab.md#adding-a-library)).
3. Paste this sketch into `sketch.ino` and click **Run**.

<!-- code: apps/stepper-accel/sketch/sketch.ino -->
```cpp
/*
 * stepper-accel: speed up and slow down smoothly with AccelStepper.
 * Smart Prosthetics and Robotic Systems (14:125:444)
 *
 * AccelStepper keeps count of the position in steps and ramps the pulse
 * rate up at the start of a move and down at the end.
 * Needs the sketch library "AccelStepper".
 */

#include <AccelStepper.h>

#define STEP_PIN   2
#define DIR_PIN    5
#define ENABLE_PIN 8

#define STEPS_PER_REV 800   // quarter-step

// DRIVER means "a driver with STEP and DIR inputs", like the A4988.
AccelStepper stepper(AccelStepper::DRIVER, STEP_PIN, DIR_PIN);

void setup() {
  pinMode(ENABLE_PIN, OUTPUT);
  digitalWrite(ENABLE_PIN, LOW);     // drivers on

  stepper.enableOutputs();           // set STEP and DIR as outputs
  stepper.setMinPulseWidth(5);       // STEP pulse width in microseconds (the A4988 needs 1)
  stepper.setMaxSpeed(1600);         // top speed, steps per second (2 rev/s)
  stepper.setAcceleration(800);      // steps per second, per second
}

void loop() {
  stepper.moveTo(4 * STEPS_PER_REV); // target: 4 revolutions from the start
  stepper.runToPosition();           // step until the target is reached
  delay(1000);

  stepper.moveTo(0);                 // back to the start
  stepper.runToPosition();
  delay(1000);
}
```

**Check:** the motor speeds up smoothly for about 2 seconds, slows down for about 2
seconds, and stops after four revolutions. Then it returns the same way. It should sound
smooth, with no clunk at either end. The whole move took 3.9 s on our board.

What to notice in the code:

- **AccelStepper counts steps.** `moveTo(3200)` means "go to position 3200", measured in
  steps from where the motor was when the sketch started. `moveTo(0)` returns to the
  start. `currentPosition()` reads the count.
- **`runToPosition()` blocks.** It doesn't return until the move is finished, so nothing
  else in the sketch runs during the move.
- **`setMinPulseWidth(5)`** makes each STEP pulse 5 µs long. The Uno Q is fast enough
  that the library's default pulse could be shorter than the 1 µs the A4988 needs.
- **`enableOutputs()`** sets the STEP and DIR pins as outputs. Call it in `setup()`.

The functions you will use most:

| Function | What it does |
|---|---|
| `setMaxSpeed(s)` | Top speed in steps per second |
| `setAcceleration(a)` | Acceleration in steps per second, per second |
| `moveTo(p)` | Set the target position, in steps |
| `move(n)` | Set the target `n` steps from the current position |
| `run()` | Make one step if one is due. Call it over and over |
| `runToPosition()` | Call `run()` until the target is reached |
| `runToNewPosition(p)` | `moveTo(p)` then `runToPosition()` |
| `setSpeed(s)` and `runSpeed()` | Run at a constant speed with no ramp |
| `currentPosition()` | The step count now |
| `distanceToGo()` | Steps left to the target |
| `setCurrentPosition(p)` | Declare that the motor is at `p` now, and stop |
| `stop()` | Change the target so the motor slows down and stops |

### Choosing speed and acceleration

With `setMaxSpeed(1600)` and `setAcceleration(800)`, the motor takes 1600 / 800 = 2
seconds to reach top speed, and covers 1600 steps while doing so. Slowing down takes the
same again. So in the 3200-step move above, the motor reaches top speed exactly half-way
and starts slowing straight away. A longer move would hold top speed in the middle, as
in the animation. A shorter one never reaches it.

Higher acceleration makes moves quicker and missed steps more likely. Find the limits by
experiment: raise one number until the motor stalls or makes a grinding noise, then go
back to about half of that.

## Step 16: Find zero with a limit switch

**App:** `homing`. Library: **AccelStepper**.

When the power comes on, a stepper has no idea where it is. The step count starts at
zero wherever the joint happens to be. **Homing** fixes that: the joint moves slowly
toward its limit switch, and the position where the switch trips becomes zero. From then
on the step count means something.

1. Create a new app called `homing` and add the **AccelStepper** library.
2. Paste this sketch into `sketch.ino`.
3. Move the joint by hand to somewhere in the middle of its travel, and click **Run**.
4. Open the **Serial Monitor** tab.

<!-- code: apps/homing/sketch/sketch.ino -->
```cpp
/*
 * homing: find a joint's zero position with a limit switch.
 * Smart Prosthetics and Robotic Systems (14:125:444)
 *
 * A stepper doesn't know where it is when the power comes on. Homing drives
 * the joint slowly toward a limit switch and calls that position zero.
 *
 * Switch wiring (normally closed): COM to GND, NC to the pin.
 *   not pressed -> the switch connects the pin to GND -> LOW
 *   pressed, or a wire has come off -> the pull-up wins -> HIGH
 */

#include <AccelStepper.h>

#define STEP_PIN   2
#define DIR_PIN    5
#define ENABLE_PIN 8
#define LIMIT_PIN  10               // joint 1 limit switch

#define HOMING_SPEED   400          // steps per second, slow
#define HOMING_DIR     -1           // -1 or +1: the direction that reaches the switch
#define BACKOFF_STEPS  100          // how far to back away from the switch
#define HOMING_TIMEOUT 20000        // give up after this many milliseconds

AccelStepper stepper(AccelStepper::DRIVER, STEP_PIN, DIR_PIN);
bool homed = false;

bool switchPressed() {
  return digitalRead(LIMIT_PIN) == HIGH;
}

// Returns true when the joint is at its zero position.
bool home() {
  if (switchPressed()) {
    Serial.println("Limit switch reads pressed before moving: check the wiring.");
    return false;
  }

  // 1. Drive toward the switch at constant speed until it is pressed.
  stepper.setSpeed(HOMING_DIR * HOMING_SPEED);
  unsigned long start = millis();
  while (!switchPressed()) {
    stepper.runSpeed();
    if (millis() - start > HOMING_TIMEOUT) {
      Serial.println("Homing timed out: the switch was never pressed.");
      return false;
    }
  }

  // 2. Back off until the switch is released.
  stepper.setCurrentPosition(0);
  stepper.runToNewPosition(-HOMING_DIR * BACKOFF_STEPS);
  if (switchPressed()) {
    Serial.println("Switch still pressed after backing off.");
    return false;
  }

  // 3. This is zero.
  stepper.setCurrentPosition(0);
  return true;
}

void setup() {
  Serial.begin(115200);
  pinMode(LIMIT_PIN, INPUT_PULLUP);
  pinMode(ENABLE_PIN, OUTPUT);
  digitalWrite(ENABLE_PIN, LOW);

  stepper.enableOutputs();
  stepper.setMinPulseWidth(5);
  stepper.setMaxSpeed(1600);
  stepper.setAcceleration(800);

  delay(2000);                      // time to open the Serial Monitor
  homed = home();
  Serial.println(homed ? "Homed." : "Not homed: the joint will not move.");
}

void loop() {
  if (!homed) return;

  // Positions are now measured from the switch.
  stepper.runToNewPosition(-HOMING_DIR * 1600);
  delay(1000);
  stepper.runToNewPosition(-HOMING_DIR * 200);
  delay(1000);
}
```

**Check:** the joint moves slowly toward the switch, stops when the lever is pressed,
backs off a little, and the Serial Monitor shows `Homed.` It then moves back and forth
between two positions.

If the joint moves **away** from the switch, switch off the 12 V supply before it reaches
the other end, and change `HOMING_DIR` from `-1` to `1`.

What to notice in the code:

- **`INPUT_PULLUP`** turns on a resistor inside the Uno Q that pulls the pin high. The
  switch, wired normally closed to ground, pulls it low. So the pin reads low until the
  lever is pressed ([Chapter 4, Step 5](electronics-4-wiring.md#step-5-connect-the-limit-switches)).
- **The sketch refuses to home if the switch reads pressed at the start.** That is what a
  broken wire looks like, and it is safer to stop than to guess.
- **Homing has a time limit.** If the switch is never pressed, the joint stops after 20
  seconds.
- **The sketch reports what happened.** Messages printed with `Serial` appear in the
  Serial Monitor tab, so you can tell a wiring fault from a timeout.

## Step 17: Move the gripper servo

**App:** `gripper-servo`. Library: **Arduino_HardwareServo**.

1. Create a new app called `gripper-servo` and add the **Arduino_HardwareServo** library.
2. Paste this sketch into `sketch.ino`.
3. Switch on the servo's 5 to 6 V supply and click **Run**.

<!-- code: apps/gripper-servo/sketch/sketch.ino -->
```cpp
/*
 * gripper-servo: move the MG996R to set angles.
 * Smart Prosthetics and Robotic Systems (14:125:444)
 *
 * The servo is told where to go by the width of a pulse sent 50 times a
 * second. write(angle) picks the width: 0 -> 500 us, 180 -> 2500 us.
 * Needs the sketch library "Arduino_HardwareServo".
 */

#include <Arduino_HardwareServo.h>

#define SERVO_PIN 9          // must be a PWM pin

#define GRIPPER_OPEN   60    // degrees: set these for your gripper
#define GRIPPER_CLOSED 120

HardwareServo gripper;
int angle = 90;

// Move one degree at a time so the gripper doesn't snap.
void moveGripper(int target, int msPerDegree) {
  target = constrain(target, 0, 180);
  while (angle != target) {
    angle += (target > angle) ? 1 : -1;
    gripper.write(angle);
    delay(msPerDegree);
  }
}

void setup() {
  gripper.attach(SERVO_PIN);
  gripper.write(angle);      // the servo jumps here from wherever it was
  delay(1000);
}

void loop() {
  moveGripper(GRIPPER_OPEN, 10);
  delay(1000);
  moveGripper(GRIPPER_CLOSED, 10);
  delay(1000);
}
```

**Check:** the servo jumps to the middle of its travel, then moves slowly between two
angles.

What to notice in the code:

- **The library is not the classic `Servo` library.** On the Uno Q, Arduino recommends
  `Arduino_HardwareServo`. The class is called `HardwareServo` and it has the same
  functions: `attach`, `write`, `writeMicroseconds`, `read`, `detach`.
- **`SERVO_PIN` must be a PWM pin.** The library uses the microcontroller's PWM hardware.
  On pin 4, which has no PWM, `attach` fails and the servo doesn't move.
- **Don't use `analogWrite` in a sketch that uses this library.** Both set up the same
  timers.
- **A servo moves as fast as it can.** `write(120)` alone makes it snap to 120. The
  `moveGripper` function gets a gentle movement by stepping one degree at a time.
- **`GRIPPER_OPEN` and `GRIPPER_CLOSED` are placeholders.** Find the right angles for your
  gripper: start in the middle and change them a few degrees at a time.

## Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| The app fails to start with a compile error about a missing `.h` file | The library was not added to this app | Add it with **Add sketch library**. Libraries are installed per app |
| The motor hums but doesn't turn | Speed too high from rest | Lower the speed, or use acceleration |
| The motor turns but ends up in the wrong place | Missed steps | Lower `setMaxSpeed` and `setAcceleration`. Check the current limit |
| The motor does nothing and turns freely by hand | Drivers disabled | The sketch must set `ENABLE_PIN` low. Check the 12 V supply |
| Nothing appears in the Serial Monitor | `Serial.begin(115200)` is missing, or the wrong console tab is open | Add it to `setup()`. Open the **Serial Monitor** tab |
| Homing reports that the switch is pressed before moving | A wire is off, or the joint is resting on the switch | Check the wiring. Move the joint off the switch |
| The servo doesn't move | No power, or grounds not joined, or not a PWM pin | Check the servo supply and the ground wire. Use pin 9 |

## Open items

| Item | What the guide assumes | Why it's open |
|---|---|---|
| Motor behaviour | The sketches turn the motors as described | Run on a bare board only: timing and logic are tested, motion is not |
| Speeds | 1600 steps/s top speed and 800 steps/s² are safe starting values | To be tuned on the arm |
| Homing direction | `HOMING_DIR` is −1 | Depends on where each switch is mounted and which way the motor plug is fitted |
| Gripper angles | 60 and 120 | Depend on the gripper design |
