# Chapter 7: Python control with the Bridge

**14:125:444 Smart Prosthetics and Robotic Systems** — Dr. Adam Gormley

[← Chapter 6: Programming the motors](electronics-6-programming.md) · [Electronics guide](electronics-guide.md) · [Chapter 8: SSH and the command line →](electronics-8-ssh.md)

---

So far every program has been a sketch that does one fixed thing. From here on the arm is
commanded from **Python**, running on the Uno Q's Linux side. Python is where the camera
and the AI model will live later in the course, so it has to be able to say "move joint 2
to 30 degrees" and have the arm do it.

This chapter builds the `arm` app: a sketch that knows how to move the four joints and
the gripper, and a Python file that tells it where to go.

> **TO CONFIRM:** the `arm` app compiles and runs on a course Uno Q, and its commands,
> timing and Python functions were tested on a board with nothing attached. It has not
> been run on a wired arm yet.

## Who does what

![Sequence of one move: Python calls move_to, which leaves a note in the sketch and returns at once; the sketch's loop runs the move and makes the pulses while Python waits and sends nothing; when the move ends the sketch sends move_done and Python continues](../../figs/python_sequence/out/python_sequence_web.png)

| | Python (`python/main.py`) | Sketch (`sketch/sketch.ino`) |
|---|---|---|
| Runs on | Linux | Microcontroller |
| Thinks in | Degrees | Steps |
| Job | Decide where the arm goes | Make the pulses that get it there |
| Sends | A target, once per move | "Done", once per move |

The two sides talk through the **Bridge** ([Chapter 3](electronics-3-uno-q.md#the-bridge)).
The sketch *provides* named functions and Python *calls* them:

```cpp
Bridge.provide("set_gripper", setGripper);   // in the sketch's setup()
```

```python
Bridge.call("set_gripper", 90)               # in main.py
```

## Three rules for motors and the Bridge

These come from measurements on a course board. Each one replaces a way of working that
looks reasonable and fails.

### 1. Run a move in a loop of its own

The usual Arduino pattern is to call `stepper.run()` once in `loop()` and let `loop()`
repeat thousands of times a second. On the Uno Q, once the Bridge is running, `loop()`
repeats only about **900 times a second**, because the Bridge pauses for a millisecond on
each pass to check for messages. A motor stepped this way can never go faster than about
900 steps a second, and it runs about 9 % slow even below that.

| Speed asked for | Got, calling `run()` once per `loop()` | Got, in a loop of its own |
|---|---|---|
| 500 steps/s | 454 | not measured |
| 1000 steps/s | 908 | 999 |
| 4000 steps/s | 908 | 3994 |
| 8000 steps/s | 908 | 7894 |

The fix is to stay inside `loop()` for the whole move: `while (still moving) run();`

### 2. A command only leaves a note

A function called over the Bridge **can run at any moment, even in the middle of a
move**. The Bridge has a thread of its own, which interrupts `loop()` to run the
function. If that function changed a motor's target while `loop()` was half-way through
working out the next step, the two would trip over each other.

So the functions Python calls never touch the steppers. Each one **writes down what was
asked for** in a variable, and returns. `loop()` reads those notes at a safe point,
between steps, and acts on them.

```cpp
volatile long targetNote[4];          // where Python wants the joints
volatile bool targetWaiting = false;  // a new target has arrived

void moveTo(long j1, long j2, long j3, long j4, long id) {   // called from Python
  targetNote[0] = j1;  targetNote[1] = j2;
  targetNote[2] = j3;  targetNote[3] = j4;
  noteId = id;
  targetWaiting = true;               // leave the note, nothing more
}
```

`volatile` tells the compiler that the variable can change at any moment, so it must be
read afresh each time.

> **Note:** the Bridge library also has `Bridge.provide_safe`, which is meant to run a
> function only between passes of `loop()`. On the version we tested (Arduino_RouterBridge
> 0.4.4) it did not: the function ran outside `loop()` in most of our trials, and always
> did so during a move. The notes pattern works whichever way the library behaves.

### 3. The sketch says when it is done

`Bridge.call` gives up after **10 seconds**, so a call can't simply wait for a long move
to finish. Because a command only leaves a note, it returns in a few milliseconds. Python
then needs some other way to know when the arm has arrived.

The obvious way is to ask: call `is_moving` every 50 ms until the answer is no. It works,
but it has a cost. Every call the sketch answers interrupts the pulse train, and **one
step pulse arrives about half a millisecond late**:

| Speed (time between pulses) | Longest gap, nothing sent during the move | Longest gap, `is_moving` asked every 50 ms |
|---|---|---|
| 1000 steps/s (1000 µs) | 1062 µs | 1545 µs |
| 4000 steps/s (250 µs) | 312 µs | 810 µs |
| 8000 steps/s (125 µs) | 184 µs | 692 µs |

At 4000 steps a second, each question makes the motor pause for three steps' worth of
time and then carry on at full speed. Twenty of those a second is a good way to make a
loaded motor lose steps.

So the arm does it the other way round. **Python sends nothing during a move.** When the
move ends, the sketch calls a function that Python provides:

```cpp
Bridge.notify("move_done", runningId);       // in the sketch, at the end of a move
```

```python
Bridge.provide("move_done", _move_done)      # in main.py
```

Python numbers each command and the sketch sends the number back. That way a "done" that
arrives late, about an earlier move, can't be mistaken for the move Python is waiting
for.

Two more things follow from the table:

- **Don't call `angles()` or `is_moving` while the arm is moving** unless you need to.
  Each is a call the sketch has to answer.
- **Keep below about 4000 steps a second.** At 8000 the pulse timing is uneven even when
  nothing interrupts it. 4000 steps a second is 112°/s on joints 2 to 4, which is faster
  than the arm should move anyway.

## Step 18: Create the arm app

1. Create a new app called `arm`.
2. Add two libraries: **AccelStepper** and **Arduino_HardwareServo**.
3. Paste this into `sketch/sketch.ino`:

<!-- code: apps/arm/sketch/sketch.ino -->
```cpp
/*
 * arm: four stepper joints and the gripper servo, commanded from Python.
 * Smart Prosthetics and Robotic Systems (14:125:444)
 *
 * The sketch knows how to make pulses. python/main.py decides where to go.
 * Python leaves a target and returns at once; loop() runs the move, then
 * tells Python it is done.
 *
 * Positions are in microsteps from where each joint was at power-on, or
 * from its limit switch once it has been homed.
 * Needs the sketch libraries "AccelStepper" and "Arduino_HardwareServo".
 */

#include <Arduino_RouterBridge.h>
#include <AccelStepper.h>
#include <Arduino_HardwareServo.h>

#define NUM_JOINTS 4
#define ENABLE_PIN 8                 // all drivers: LOW = on
#define SERVO_PIN  9                 // gripper

// Joint:                             J1  J2  J3  J4      shield socket: X Y Z A
const int STEP_PINS[NUM_JOINTS]  = {   2,  3,  4, 12 };
const int DIR_PINS[NUM_JOINTS]   = {   5,  6,  7, 13 };
const int LIMIT_PINS[NUM_JOINTS] = {  10, 11, A0, A1 };
const int HOMING_DIR[NUM_JOINTS] = {  -1, -1, -1, -1 };   // direction that reaches each switch

#define HOMING_SPEED   400           // steps per second
#define BACKOFF_STEPS  200           // steps to back away from a switch
#define HOMING_TIMEOUT 30000         // milliseconds

AccelStepper joints[NUM_JOINTS] = {
  AccelStepper(AccelStepper::DRIVER, STEP_PINS[0], DIR_PINS[0]),
  AccelStepper(AccelStepper::DRIVER, STEP_PINS[1], DIR_PINS[1]),
  AccelStepper(AccelStepper::DRIVER, STEP_PINS[2], DIR_PINS[2]),
  AccelStepper(AccelStepper::DRIVER, STEP_PINS[3], DIR_PINS[3]),
};
HardwareServo gripper;

// ---- Notes from Python.
// A function called over the Bridge can run at any moment, even in the middle
// of a move. So these functions never touch the steppers. They write down
// what was asked for, and loop() reads the notes when it is ready.

volatile long targetNote[NUM_JOINTS] = { 0, 0, 0, 0 };
volatile bool targetWaiting = false;

volatile int  speedNote[NUM_JOINTS] = { 800, 800, 800, 800 };   // steps per second
volatile int  accelNote[NUM_JOINTS] = { 800, 800, 800, 800 };   // steps per second, per second
volatile bool speedWaiting = false;

volatile int  homeWaiting = -1;      // joint to home, or -1
volatile bool stopWaiting = false;
volatile long noteId = 0;            // Python numbers its commands; this is the latest

volatile bool busy = false;          // loop() is in the middle of a move
volatile bool homed[NUM_JOINTS] = { false, false, false, false };

bool validJoint(int joint) {
  return joint >= 0 && joint < NUM_JOINTS;
}

void moveTo(long j1, long j2, long j3, long j4, long id) {
  targetNote[0] = j1;
  targetNote[1] = j2;
  targetNote[2] = j3;
  targetNote[3] = j4;
  noteId = id;
  targetWaiting = true;
}

void setSpeed(int joint, int maxSpeed, int acceleration) {
  if (!validJoint(joint)) return;
  speedNote[joint] = maxSpeed;
  accelNote[joint] = acceleration;
  speedWaiting = true;
}

void home(int joint, long id) {
  if (!validJoint(joint)) return;
  homed[joint] = false;
  noteId = id;
  homeWaiting = joint;
}

void stop() { stopWaiting = true; }

// The servo and the enable pin don't interfere with the steppers, so these
// two act straight away.
void setGripper(int angle) { gripper.write(constrain(angle, 0, 180)); }
void setEnabled(bool on) { digitalWrite(ENABLE_PIN, on ? LOW : HIGH); }

bool isMoving() { return busy || targetWaiting || homeWaiting >= 0; }
bool isHomed(int joint) { return validJoint(joint) && homed[joint]; }
long getPosition(int joint) { return validJoint(joint) ? joints[joint].currentPosition() : 0; }

// ---- Motion. Everything below runs in loop().

long runningId = 0;                  // the command loop() is carrying out

// Act on any notes that have arrived.
void readNotes() {
  if (speedWaiting) {
    speedWaiting = false;
    for (int j = 0; j < NUM_JOINTS; j++) {
      joints[j].setMaxSpeed(speedNote[j]);
      joints[j].setAcceleration(accelNote[j]);
    }
  }
  if (targetWaiting) {
    targetWaiting = false;
    stopWaiting = false;
    runningId = noteId;
    for (int j = 0; j < NUM_JOINTS; j++) joints[j].moveTo(targetNote[j]);
  }
  if (stopWaiting) {
    stopWaiting = false;
    for (int j = 0; j < NUM_JOINTS; j++) joints[j].stop();   // slow down and stop
  }
}

// Step every joint toward its target until all have arrived.
void runMove() {
  bool active = true;
  while (active) {
    readNotes();
    active = false;
    for (int j = 0; j < NUM_JOINTS; j++) {
      if (joints[j].run()) active = true;
    }
  }
}

bool switchPressed(int joint) {
  // Normally-closed switch to GND: LOW = not pressed, HIGH = pressed or wire off.
  return digitalRead(LIMIT_PINS[joint]) == HIGH;
}

// Run one joint at constant speed until the switch state equals `pressed`.
// Returns false if that takes more than maxSteps, too long, or stop is asked.
bool seekSwitch(int joint, bool pressed, int direction, long maxSteps) {
  AccelStepper &m = joints[joint];
  long start = m.currentPosition();
  unsigned long t0 = millis();
  m.setSpeed(direction * HOMING_SPEED);
  while (switchPressed(joint) != pressed) {
    m.runSpeed();
    if (stopWaiting) return false;
    if (millis() - t0 > HOMING_TIMEOUT) return false;
    if (maxSteps > 0 && labs(m.currentPosition() - start) > maxSteps) return false;
  }
  return true;
}

void runHoming(int joint) {
  int toward = HOMING_DIR[joint];
  bool found =
      // If the joint is already on its switch, move off it first.
      (!switchPressed(joint) || seekSwitch(joint, false, -toward, 4 * BACKOFF_STEPS))
      && seekSwitch(joint, true, toward, 0)                        // find the switch
      && seekSwitch(joint, false, -toward, 4 * BACKOFF_STEPS);     // release it
  stopWaiting = false;
  if (!found) {
    joints[joint].setCurrentPosition(joints[joint].currentPosition());   // stop where it is
    return;
  }
  joints[joint].setCurrentPosition(0);                             // this is zero
  joints[joint].runToNewPosition(-toward * BACKOFF_STEPS);         // rest clear of the switch
  homed[joint] = true;
}

void setup() {
  pinMode(ENABLE_PIN, OUTPUT);
  digitalWrite(ENABLE_PIN, HIGH);               // drivers off until Python asks

  for (int j = 0; j < NUM_JOINTS; j++) {
    pinMode(LIMIT_PINS[j], INPUT_PULLUP);
    joints[j].enableOutputs();                  // STEP and DIR as outputs
    joints[j].setMinPulseWidth(5);              // microseconds
    joints[j].setMaxSpeed(speedNote[j]);
    joints[j].setAcceleration(accelNote[j]);
  }

  gripper.attach(SERVO_PIN);

  Bridge.begin();
  Bridge.provide("move_to", moveTo);
  Bridge.provide("set_speed", setSpeed);
  Bridge.provide("home", home);
  Bridge.provide("stop", stop);
  Bridge.provide("set_gripper", setGripper);
  Bridge.provide("set_enabled", setEnabled);
  Bridge.provide("is_moving", isMoving);
  Bridge.provide("is_homed", isHomed);
  Bridge.provide("position", getPosition);
}

void loop() {
  if (homeWaiting >= 0) {
    int joint = homeWaiting;
    busy = true;
    homeWaiting = -1;
    runningId = noteId;
    runHoming(joint);
    busy = false;
    Bridge.notify("move_done", runningId);      // tell Python
  } else if (targetWaiting) {
    busy = true;
    runMove();
    busy = false;
    Bridge.notify("move_done", runningId);      // tell Python
  } else if (speedWaiting || stopWaiting) {
    readNotes();                                // nothing is moving: just take the note
  }
}
```

4. Paste this into `python/main.py`:

<!-- code: apps/arm/python/main.py -->
```python
"""arm: command the four joints and the gripper from Python.

Smart Prosthetics and Robotic Systems (14:125:444)

The sketch (sketch/sketch.ino) makes the pulses. This file decides where the
arm goes, in degrees, and waits for each move to finish.
"""

import threading
import time

from arduino.app_utils import App, Bridge

# Motor steps for one degree of each joint.
MOTOR_STEPS = 200 * 4                # 200 full steps x quarter-step
GEAR_RATIO = [8, 16, 16, 16]         # J1 belt; J2 gearbox; J3 and J4 belts
STEPS_PER_DEGREE = [MOTOR_STEPS * ratio / 360 for ratio in GEAR_RATIO]

# The sketch tells us when a move has finished, so we never have to ask while
# the motors are running. Each command gets a number, and the sketch sends the
# number back, so a late message about an old move can't be mistaken for news
# about the latest one.
_idle = threading.Event()
_idle.set()
_command = 0


def _move_done(command):
    if command == _command:
        _idle.set()


Bridge.provide("move_done", _move_done)


def _next_command():
    global _command
    _command += 1
    _idle.clear()
    return _command


def wait_until_idle(timeout=60.0):
    """Block until the sketch reports that the move has finished."""
    if _idle.wait(timeout):
        return
    if Bridge.call("is_moving"):         # still going after all this time
        Bridge.call("stop")
        raise TimeoutError("the move did not finish")
    _idle.set()                          # it finished; we missed the message


def enable(on=True):
    """Switch the stepper drivers on (motors hold position) or off."""
    Bridge.call("set_enabled", on)


def set_speed(joint, degrees_per_second, acceleration):
    """Set a joint's top speed (deg/s) and acceleration (deg/s per second)."""
    k = STEPS_PER_DEGREE[joint]
    Bridge.call("set_speed", joint, round(degrees_per_second * k), round(acceleration * k))


def move_to(angles, wait=True):
    """Move all four joints to `angles`, a list of four angles in degrees."""
    steps = [round(angle * k) for angle, k in zip(angles, STEPS_PER_DEGREE)]
    Bridge.call("move_to", *steps, _next_command())
    if wait:
        wait_until_idle()


def stop():
    """Slow down and stop. Safe to call at any time."""
    Bridge.call("stop")


def angles():
    """Where the sketch thinks each joint is, in degrees."""
    return [Bridge.call("position", j) / STEPS_PER_DEGREE[j] for j in range(4)]


def home(joint):
    """Drive a joint to its limit switch and call that zero. True if it worked."""
    Bridge.call("home", joint, _next_command())
    wait_until_idle(timeout=90.0)
    return Bridge.call("is_homed", joint)


def set_gripper(angle):
    """Send the gripper servo to an angle from 0 to 180."""
    Bridge.call("set_gripper", angle)


def demo():
    """A short test: small moves on every joint, then the gripper."""
    for joint in range(4):
        set_speed(joint, degrees_per_second=30, acceleration=60)
    enable(True)

    print("Moving to 10 degrees on every joint", flush=True)
    move_to([10, 10, 10, 10])
    print("Now at", [round(a, 1) for a in angles()], flush=True)

    set_gripper(60)
    time.sleep(1)
    set_gripper(120)
    time.sleep(1)

    print("Moving back to zero", flush=True)
    move_to([0, 0, 0, 0])
    print("Now at", [round(a, 1) for a in angles()], flush=True)
    enable(False)


ran = False


def loop():
    global ran
    if not ran:
        ran = True
        time.sleep(2)                # give the sketch time to start
        demo()
    time.sleep(1)


App.run(user_loop=loop)
```

How the sketch is organised:

- **Notes** (`targetNote`, `speedNote`, `homeWaiting`, `stopWaiting`, `noteId`) hold what
  Python last asked for.
- **Command functions** (`moveTo`, `setSpeed`, `home`, `stop`) only write notes.
  `setGripper` and `setEnabled` act directly, because the servo and the enable pin have
  nothing to do with the steppers' step timing.
- **`loop()`** does nothing until a note is waiting. Then it runs the move to the end,
  inside `runMove()` or `runHoming()`, and sends `move_done` to Python.
- **`runMove()`** reads any new notes, then calls `run()` on all four joints, over and
  over, until none has anything left to do. All four joints move at the same time, each
  with its own speed and acceleration. A new target that arrives during a move is picked
  up on the next pass, and the joints turn smoothly toward it.
- **`isMoving()`** is true while a move is running or a note is still waiting. Python
  only uses it as a fallback.
- **`setup()`** leaves the drivers **off**. The motors get no power until Python calls
  `enable(True)`.

How the Python file is organised:

- **`STEPS_PER_DEGREE`** converts joint angles to motor steps, from the gear ratios in
  [Chapter 1](electronics-1-steppers.md#from-pulses-to-joint-angle).
- **`move_to([j1, j2, j3, j4])`** sends the target and, by default, waits until the arm
  has arrived.
- **`_move_done()`** is the function the sketch calls at the end of a move. It runs in a
  thread of its own, so all it does is set a flag (a `threading.Event`).
- **`wait_until_idle()`** waits for that flag. If a move takes longer than its time limit,
  it tells the arm to stop and raises an error.
- **`demo()`** is a short test. Replace it with your own sequence.

## Step 19: Run the demo

1. Check that the arm is free to move through 10° on every joint. Switch on the 12 V
   supply and the servo supply.
2. Click **Run**, and open the **Python** tab of the console.

**Check:** the drivers switch on and the motors hold. All four joints move 10° together,
the gripper moves, the joints return, and the motors release. The console shows:

```text
Moving to 10 degrees on every joint
Now at [10.0, 10.0, 10.0, 10.0]
Moving back to zero
Now at [0.0, 0.0, 0.0, 0.0]
```

"Zero" here is wherever each joint was when the app started. To make zero mean the same
place every time, home each joint first: `home(0)` for joint 1, and so on. Homing needs
the limit switches from [Chapter 4](electronics-4-wiring.md#step-5-connect-the-limit-switches).

> **Caution:** A joint numbered 1 in this guide is joint **0** in the code, because
> Python and C++ count from zero. `home(0)` homes the waist. `move_to` takes the four
> angles in order: waist, shoulder, elbow, wrist.

## Step 20: Write your own moves

Everything the arm can do is in these functions. Change `demo()` to try them.

| Python function | What it does |
|---|---|
| `enable(True)` / `enable(False)` | Power the motors (they hold position) or release them |
| `set_speed(joint, degrees_per_second, acceleration)` | Top speed and acceleration of one joint |
| `move_to([a1, a2, a3, a4])` | Move all joints to these angles and wait |
| `move_to([...], wait=False)` | Start the move and return at once |
| `wait_until_idle()` | Wait for the current move to end |
| `angles()` | The current angle of each joint, from the step counts |
| `home(joint)` | Home one joint on its limit switch. Returns `True` if it worked |
| `set_gripper(angle)` | Send the gripper to an angle from 0 to 180 |
| `stop()` | Slow down and stop, at any time |

For example, a pick-and-place sequence is a list of poses:

```python
def pick_and_place():
    enable(True)
    set_gripper(60)                      # open
    move_to([0, 30, -45, 15])            # above the object
    set_gripper(120)                     # close
    time.sleep(0.5)                      # give the servo time to grip
    move_to([90, 30, -45, 15])           # swing the waist round
    set_gripper(60)                      # release
    move_to([0, 0, 0, 0])
    enable(False)
```

The angles in this example are made up. Find your own by moving one joint at a time in
small steps.

The limits of the joints, measured in the CAD model from the straight-up position, are:

| Joint | Travel |
|---|---|
| J1 waist | ±124° |
| J2 shoulder | ±63° |
| J3 elbow | −94° to +103° |
| J4 wrist | −94° to +103° |

The program doesn't enforce these yet. Nothing stops `move_to` from driving a joint past
its limit.

> **Caution:** `set_gripper` returns as soon as the command is sent, not when the servo
> has arrived. Add a short `time.sleep` after it before the arm moves on.

## What was measured

On a course Uno Q with nothing attached, counting the steps the sketch made:

| Test | Result |
|---|---|
| All joints 60° at 30°/s, 60°/s² | 2.48 s (calculated: 2.50 s) |
| Joint 1, 90° at 90°/s, 180°/s² | 1.48 s (calculated: 1.50 s) |
| `stop` during a move | Slowed and stopped in 0.5 s, as the acceleration predicts |
| New target sent during a move | Turned round and finished at the new target |
| 100 targets sent as fast as Python could | Finished at the last one, no errors |
| `home()` with no switch connected | Returned `False` after 2 s without hanging |
| 30 short moves, each waited for | All 30 reported done, none early |
| One `Bridge.call` | About 6 ms |
| "Done" reaching Python after a move ends | About 11 ms |

## Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| `TimeoutError: Request '...' timed out after 10s` | The sketch is not running, or a provided function is waiting for something | Check the app started without compile errors. Functions called from Python must only leave a note |
| The motors are slow and rough | `run()` is being called once per `loop()` | Keep the `while` loop inside `runMove()` |
| `Now at` shows the right angles but the arm didn't get there | Missed steps: the count is only what was asked for | Lower the speed and acceleration, check the current limits |
| The joints move the wrong way | Motor plug orientation | Turn the plug round with the 12 V off, or negate that joint's angle in Python |
| `home()` returns `False` | The switch stays pressed, was never reached, or the direction is wrong | Check the switch wiring and `HOMING_DIR` for that joint |
| Nothing happens and the motors turn freely | The drivers are off | Call `enable(True)` first |

## Open items

| Item | What the guide assumes | Why it's open |
|---|---|---|
| Arm motion | The app moves a wired arm as described | Tested on a bare board only |
| Step timing under load | With nothing sent during a move, the pulse timing is even enough for the motors | Measured in software on a bare board, not with a motor and load |
| Joint directions and zero | Positive angles and the zero pose match the CAD model | Depend on plug orientation and where the limit switches mount |
| Travel limits | Listed above, not enforced in code | Need the zero pose to be defined first |
| Speeds | 30°/s and 60°/s² in the demo | To be tuned on the arm |
