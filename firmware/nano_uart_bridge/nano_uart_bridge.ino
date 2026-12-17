// Nano 33 BLE Sense Rev2, Arduino Mbed Nano 4.6.0. Binary only, manual reset.
#include <Arduino.h>
#include "USB/PluggableUSBSerial.h"
#include "Bridge.h"

Bridge bridge;

void setup() {
  Serial.begin(115200);
  Serial1.begin(115200, SERIAL_8N1);
}

void loop() {
  // Use the core's CDC object directly. Its bool conversion sleeps for 1 ms.
  bridge.poll(_SerialUSB, Serial1);
}
