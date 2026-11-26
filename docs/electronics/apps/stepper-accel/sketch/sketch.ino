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
