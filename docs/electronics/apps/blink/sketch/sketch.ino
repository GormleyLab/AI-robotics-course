/*
 * blink: the first app.
 * Smart Prosthetics and Robotic Systems (14:125:444)
 *
 * Blinks the red channel of RGB LED 3 and counts on the Serial Monitor.
 * The Uno Q's LEDs are active low: LOW turns one on, HIGH turns it off.
 */

int count = 0;

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);     // LED_BUILTIN is LED 3, red
  Serial.begin(115200);
}

void loop() {
  digitalWrite(LED_BUILTIN, LOW);   // on
  delay(500);
  digitalWrite(LED_BUILTIN, HIGH);  // off
  delay(500);

  count++;
  Serial.print("Blink ");
  Serial.println(count);
}
