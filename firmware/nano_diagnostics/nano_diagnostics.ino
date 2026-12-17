// USB serial and onboard LED only. No external connections required.
#include <Arduino.h>

unsigned long lastHeartbeat = 0;
bool ledOn = false;

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, LOW);
  Serial.begin(115200);
  // Continue blinking even when no USB serial monitor is attached.
  const unsigned long started = millis();
  while (!Serial && millis() - started < 3000) {
    delay(10);
  }
}

void loop() {
  const unsigned long now = millis();
  if (now - lastHeartbeat >= 1000) {
    lastHeartbeat = now;
    ledOn = !ledOn;
    digitalWrite(LED_BUILTIN, ledOn ? HIGH : LOW);
    if (Serial) {
      Serial.print("{\"firmware\":\"orbit-nano-diagnostics-v1\",\"uptime_ms\":");
      Serial.print(now);
      Serial.println("}");
    }
  }
}
