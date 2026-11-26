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
