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
