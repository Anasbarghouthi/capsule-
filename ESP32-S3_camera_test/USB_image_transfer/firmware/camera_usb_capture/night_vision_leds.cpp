#include <Arduino.h>
#include "night_vision_leds.h"

namespace {
constexpr int IR_ENABLE_PIN = 47;
constexpr uint32_t IR_SETTLE_MS = 250;
}

void initNightVisionLighting() {
  pinMode(IR_ENABLE_PIN, OUTPUT);
  stopNightVisionLighting();
}

void startNightVisionLighting() {
  digitalWrite(IR_ENABLE_PIN, HIGH);
  delay(IR_SETTLE_MS);
}

void stopNightVisionLighting() {
  digitalWrite(IR_ENABLE_PIN, LOW);
}
