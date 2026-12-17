# Roadmap

## 1. Hardware bring-up

- [x] Inspect macOS, USB registry and serial device nodes.
- [x] Detect a connected Arduino Nano 33 BLE family device.
- [x] Confirm the physical Sense Rev2 variant and USB-only wiring (user confirmed).
- [x] Check Homebrew, Arduino CLI and PlatformIO availability.
- [x] Install and verify the official board core and sensor libraries.
- [x] Establish Git project structure and credential exclusions.
- [x] Compile USB/LED diagnostics and Sense Rev2 sensor diagnostics.
- [x] Obtain explicit approval for the first Arduino firmware replacement.
- [x] Upload and capture valid serial heartbeats at one-second intervals.
- [x] User observed the basic diagnostic LED blinking.
- [x] Approve sensor firmware and upload it to the confirmed board.
- [x] Verify all sensor groups initialize and emit data.
- [x] Exercise motion, environmental, optical and microphone responses with the user.
- [x] Detect all four gesture codes during user-assisted swipes (up/down/left/right).

## 2. ESP32-CAM

- [ ] Confirm actual module, pin labels and available power supply.
- [ ] Resolve Nano USB-to-UART feasibility, manual boot controls and power independently.
- [x] Verify documented UART mapping, electrical levels and manual ROM boot procedure.
- [x] Compile fixed-115200 binary bridge firmware without uploading.
- [ ] Confirm actual ESP32-CAM pin labels and suitable existing 5 V supply.
- [x] Upload approved Nano bridge firmware.
- [x] Test Nano UART loopback with 32-byte batches.
- [ ] Resolve repeatable loss of 64 bytes per tested 256-byte burst before programming.
- [ ] Verify UART with an unpowered wiring inspection and a read-only chip identification probe.
- [ ] Implement Wi-Fi station mode, bounded reconnects, `/health` and a minimal HTTP page.
- [ ] Keep credentials local; do not expose the device to the public Internet.
- [ ] Approve ESP32 firmware replacement, upload, and test over the LAN.

## 3. Satellite wallpaper

- [ ] Identify TV model, webOS version and local browser capabilities.
- [ ] Evaluate free satellite imagery coverage, cadence, timestamps, caching and attribution.
- [ ] Build a Mac-hosted wallpaper app with fallback, stale status and TV remote navigation.
- [ ] Test actual TV rendering, long sessions, refresh recovery and browser limitations.

## 4. Smart home, storage and gestures

- [ ] Define sensor message schema and Arduino-to-ESP32 transport.
- [ ] Build dashboard controls with clear focus, readable type and restrained motion.
- [ ] Inspect router USB/storage support without modifying firmware or disk contents.
- [ ] Evaluate Mac-hosted media serving using the existing HDD without formatting.
- [ ] Measure gesture accuracy and false positives before adding TinyML.
