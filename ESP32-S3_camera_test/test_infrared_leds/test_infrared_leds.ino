// DFRobot DFR1154: GPIO47 controls the built-in infrared LEDs.
constexpr int IR_LED_ENABLE_PIN = 47;

void setup() {
  pinMode(IR_LED_ENABLE_PIN, OUTPUT);
  digitalWrite(IR_LED_ENABLE_PIN, HIGH);
}

void loop() {
  // Leave the infrared LEDs on for the hardware test.
  delay(1000);
}
