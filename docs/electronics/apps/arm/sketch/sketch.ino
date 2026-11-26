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
