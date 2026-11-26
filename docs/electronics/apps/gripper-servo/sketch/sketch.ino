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
