// Sense Rev2 only. Reports to USB; requires no external wiring.
#include <Arduino.h>
#include <Arduino_BMI270_BMM150.h>
#include <Arduino_HS300x.h>
#include <Arduino_LPS22HB.h>
#include <Arduino_APDS9960.h>
#include <PDM.h>
#include <math.h>

bool imuOK = false, climateOK = false, pressureOK = false;
bool opticalOK = false, microphoneOK = false;
unsigned long lastReport = 0;
volatile unsigned long microphoneSamples = 0;
volatile int microphonePeak = 0;

void onMicrophoneData() {
  short samples[256];
  const int available = PDM.available();
  const int requested = available < (int)sizeof(samples) ? available : sizeof(samples);
  const int bytes = PDM.read(samples, requested);
  for (int i = 0; i < bytes / (int)sizeof(short); ++i) {
    const int magnitude = abs((int)samples[i]);
    if (magnitude > microphonePeak) microphonePeak = magnitude;
  }
  microphoneSamples += bytes / sizeof(short);
}

void reportStatus() {
  Serial.print("{\"type\":\"sensor_status\",\"imu\":");
  Serial.print(imuOK ? "true" : "false");
  Serial.print(",\"climate\":"); Serial.print(climateOK ? "true" : "false");
  Serial.print(",\"pressure\":"); Serial.print(pressureOK ? "true" : "false");
  Serial.print(",\"optical\":"); Serial.print(opticalOK ? "true" : "false");
  Serial.print(",\"microphone\":"); Serial.print(microphoneOK ? "true" : "false");
  Serial.println("}");
}

void reportNumber(const char* name, float value) {
  Serial.print("{\"type\":\""); Serial.print(name);
  Serial.print("\",\"value\":");
  if (isfinite(value)) Serial.print(value, 4);
  else Serial.print("null");
  Serial.println("}");
}

void reportVector(const char* name, float x, float y, float z) {
  if (!isfinite(x) || !isfinite(y) || !isfinite(z)) return;
  Serial.print("{\"type\":\""); Serial.print(name);
  Serial.print("\",\"xyz\":[");
  Serial.print(x, 4); Serial.print(',');
  Serial.print(y, 4); Serial.print(','); Serial.print(z, 4);
  Serial.println("]}");
}

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  const unsigned long started = millis();
  while (!Serial && millis() - started < 3000) delay(10);
  imuOK = IMU.begin();
  climateOK = HS300x.begin();
  pressureOK = BARO.begin();
  opticalOK = APDS.begin();
  PDM.onReceive(onMicrophoneData);
  microphoneOK = PDM.begin(1, 16000);
}

void loop() {
  // Poll gestures continuously; report only recognized directions.
  if (opticalOK && APDS.gestureAvailable()) {
    const int gesture = APDS.readGesture();
    if (Serial && gesture != GESTURE_NONE) reportNumber("gesture_code", gesture);
  }
  const unsigned long now = millis();
  if (now - lastReport < 1000) return;
  lastReport = now;
  digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));

  noInterrupts();
  const unsigned long count = microphoneSamples;
  const int peak = microphonePeak;
  microphoneSamples = 0;
  microphonePeak = 0;
  interrupts();
  if (!Serial) return;

  Serial.println("{\"firmware\":\"orbit-nano-sensors-v1\"}");
  reportNumber("uptime_ms", now);
  reportStatus();
  float x, y, z;
  if (imuOK && IMU.accelerationAvailable() && IMU.readAcceleration(x, y, z))
    reportVector("acceleration_g", x, y, z);
  if (imuOK && IMU.gyroscopeAvailable() && IMU.readGyroscope(x, y, z))
    reportVector("gyroscope_dps", x, y, z);
  if (imuOK && IMU.magneticFieldAvailable() && IMU.readMagneticField(x, y, z))
    reportVector("magnetic_field_uT", x, y, z);
  if (climateOK) {
    reportNumber("temperature_c", HS300x.readTemperature());
    reportNumber("humidity_percent", HS300x.readHumidity());
  }
  if (pressureOK) reportNumber("pressure_kPa", BARO.readPressure());
  if (opticalOK && APDS.proximityAvailable())
    reportNumber("proximity_raw", APDS.readProximity());
  if (opticalOK && APDS.colorAvailable()) {
    int r, g, b, clear;
    if (APDS.readColor(r, g, b, clear)) {
      reportVector("color_rgb_raw", r, g, b);
      reportNumber("color_clear_raw", clear);
    }
  }
  if (microphoneOK) {
    reportNumber("microphone_samples", count);
    reportNumber("microphone_peak_raw", peak);
  }
}
