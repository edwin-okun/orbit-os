# Progress log

See [bridge validation](bridge-validation.md) for the revision following the first loopback test. The jumper was removed and USB reconnected.

## Approved Nano bridge upload

Verified the same Nano serial (withheld) and matching source and binary hashes. Uploaded the approved bridge with Arduino CLI. The uploader wrote 21 pages, reset the board and exited successfully. USB returned at `/dev/cu.usbmodem1201`. See `build/nano_uart_bridge/upload.log`. The user confirmed a socket jumper joining only TX and RX. After reconnect, CLI discovery stalled and the processes were killed. The macOS USB registry confirmed the same board and port. At 115200 8N1, two independent single-write tests each echoed the 14-byte message and returned only 192 of 256 bytes on the next write. With 32-byte batches and a wait for each echo, all 14, 256 and 1024 bytes returned exactly with no extras. This demonstrates two-way communication with pacing. The cause of burst loss remains unresolved. The serial port was closed after testing. No ESP32 connection or write.

## 2026-12-18 — photo inspection

The Nano UART pair is marked for a future loopback test. The ESP32-CAM reset button is visible, but its header labels and supply still need confirmation. Bridge upload is awaiting approval. No hardware changes.

## 2026-12-18 — initial bring-up

- Workspace contained an existing Git repository with no commits and no project files.
- Executed `system_profiler SPUSBDataType`, `ioreg -p IOUSB`, `ls /dev/cu.*` and `ls /dev/tty.*`.
- The requested profiler type returned no output. Checked `system_profiler -listDataTypes` and used the supported `SPUSBHostDataType` successfully.
- Connected Arduino enumerates as Nano 33 BLE, 2341:805A, serial (withheld), `/dev/cu.usbmodem1201`. The user subsequently confirmed Sense Rev2 identity and USB-only wiring.
- Homebrew present; Arduino CLI and PlatformIO initially absent. Installed Arduino CLI 1.6.1 under `.tools/bin`, verified official SHA256 `cd697d98d9ae4453e20d3858cb10526180a6cf1d56bf410894ffaee74a8e1c72`.
- Initial network request was blocked by sandbox DNS; an approved network-enabled download succeeded. Tool and board installation remain local to the workspace.
- Added project instructions, documentation, reproducible setup and compile scripts, USB/LED firmware, and sensor diagnostics with a manual acceptance procedure.
- At the end of initial bring-up, no serial port had been opened and no firmware had been uploaded. See the subsequent approved upload below for the current state.

### Next gate

Basic and sensor firmware approvals, uploads, serial verification and user-assisted sensor response checks are complete. Next: resolve ESP32-CAM power and physical pin labels before proposing wiring or replacing the Nano's sensor firmware with bridge firmware. ESP32 bring-up requires separate bridge/ESP32 firmware approvals. No external wiring is authorized yet.

### Build evidence

- CLI `1.6.1`; board core `arduino:mbed_nano@4.6.0`; target `arduino:mbed_nano:nano33ble`.
- Pinned libraries: Arduino_BMI270_BMM150 1.2.3, Arduino_HS300x 1.0.0, Arduino_LPS22HB 1.0.2 and Arduino_APDS9960 1.0.4; PDM comes from the board core. These are reproducible tested pins, not a claim that all are the latest releases.
- `./scripts/arduino board list --json`: matched the USB device to the expected FQBN without opening a serial monitor.
- `./scripts/compile-nano`: exit 0; 85,640 bytes program storage, 44,560 bytes global RAM.
- `./scripts/compile-nano nano_sensors`: exit 0; 120,312 bytes program storage, 46,816 bytes global RAM.
- Build warnings originate in the vendor core: low-frequency clock source defaults to crystal; sensor build also reports PDM member initialization ordering warnings. No sketch-source warning or compilation error was observed.
- `bash -n scripts/arduino scripts/compile-nano scripts/setup-arduino`: exit 0. Fresh-machine bootstrap has not been exercised end to end; its individual download, checksum, installation and compilation steps ran successfully here.
- Build logs are retained in ignored `build/nano_diagnostics/compile.log` and `build/nano_sensors/compile.log`.
- At initial build completion, hardware execution was unverified. The project was local at that stage.

## 2026-12-18 — approved basic firmware upload and serial verification

- User explicitly approved replacing existing Arduino firmware with the basic diagnostic sketch and requested upload and serial verification.
- Refreshed `./scripts/arduino board list --json` and confirmed the same FQBN, 2341:805A VID/PID, USB serial (withheld) and `/dev/cu.usbmodem1201`.
- Confirmed unchanged source SHA256 `e8aa7093da9ab35596e277a619137f0c48f84420453ef3ce4764f2ed42a6720d` and binary SHA256 `d3d564ac2e259fce76a563cc382ac58cd7fef71ffb0c6885da121afc0b1305d7`.
- Initial sandboxed upload exited 1 (`No device found on cu.usbmodem1201`). Retried with approved USB access outside the sandbox.
- Successful command: `./scripts/arduino upload --verbose --fqbn arduino:mbed_nano:nano33ble --port /dev/cu.usbmodem1201 --input-dir build/nano_diagnostics firmware/nano_diagnostics`, exit 0.
- Bootloader identified `nRF52840-QIAA`, wrote 21 pages, reset the board and returned the upload port. Full log: ignored `build/nano_diagnostics/upload.log`.
- A non-interactive monitor subprocess exited without output; switched to an interactive PTY and captured output using `./scripts/arduino monitor --port /dev/cu.usbmodem1201 --config baudrate=115200 --quiet | tee build/nano_diagnostics/serial.log`.
- Parsed all 21 nonempty serial lines as JSON, verified firmware identity `orbit-nano-diagnostics-v1` and exact 1,000 ms uptime increments from 39,019 through 59,019 ms. Validation exited 0. Summary: ignored `build/nano_diagnostics/serial-summary.json`.
- Closed the monitor with Ctrl-C after capture. The monitor's interrupted exit is expected; the serial data validation passed.
- Confirmed firmware execution and device-to-host USB communication. No separate flash readback comparison was performed. LED behavior has not been visually observed, and the basic firmware has no host command protocol to test.
- Sensor diagnostic firmware remains compiled only. No sensor or bridge firmware was uploaded; ESP32, router and HDD were not modified.

## 2026-12-18 — approved sensor diagnostics and assisted tests

- The user reported the basic diagnostic yellow LED blinking, then explicitly approved uploading sensor diagnostics and testing the onboard sensors.
- Refreshed board discovery: same `arduino:mbed_nano:nano33ble`, 2341:805A, USB serial (withheld), `/dev/cu.usbmodem1201`.
- Recompiled `./scripts/compile-nano nano_sensors`: exit 0, 120,312 bytes program storage and 46,816 bytes global RAM.
- Source SHA256: `67fa6555ede6ee7b7821b49fda845b2f0a9a6467ccb96dcc8646d0c9144f04b5`; binary SHA256: `3d6e02811761cb6dbbb7a5292d140e4a1c820a8f2a64f4542535d4209b0e5e57`.
- Uploaded with approved USB access: `./scripts/arduino upload --verbose --fqbn arduino:mbed_nano:nano33ble --port /dev/cu.usbmodem1201 --input-dir build/nano_sensors firmware/nano_sensors`, exit 0. Bootloader wrote 30 pages and reset the board.
- Monitored interactively at 115200 and captured `build/nano_sensors/serial.log`. Firmware identity: `orbit-nano-sensors-v1`. All five initialization flags (IMU, climate, pressure, optical, microphone) were true across 269 status reports.
- The user completed tilt/rotate, optical cover/uncover, directional hand swipes and nearby clap actions. Motion vectors, gyro rates, optical counts and microphone peaks responded. Environmental values varied; pressure remained stable without a controlled stimulus.
- First gesture sequence detected up only. Requested a focused retry with the board flat; the user confirmed completing it. Final capture contains up 3, down 3, left 1, right 1. No firmware change was needed for the retry.
- Final capture spans uptime 11,294–279,464 ms. Temperature: 28.254–30.1575°C; humidity: 56.427–77.6172%; pressure: 82.6775–82.6898 kPa. Microphone: 15,872–16,128 samples per interval, raw peak 15–19,797. Audio was not stored.
- Closed monitor with Ctrl-C. Replayed completed capture using `python3 scripts/summarize-sensors.py build/nano_sensors/serial.log > build/nano_sensors/serial-summary.json`: exit 0, acquisition check PASS. Checks: expected firmware/status/measurement streams, successful initialization flags, finite numbers, increasing uptime and nonempty microphone intervals.
- Full compile/upload/serial logs and summary are under ignored `build/nano_sensors/`. Added a dependency-free serial summary script for reproducible checks; it does not certify calibration, physical accuracy or gesture recognition success rate.
- All onboard sensor types produced data. Pressure accuracy, environmental calibration, compass accuracy and gesture-to-swipe correspondence were not measured. Sensor firmware remains running; no bridge firmware, ESP32 firmware, router firmware or disk contents were changed.

## 2026-12-18 — USB-to-UART investigation, no firmware replacement

- User authorized investigating the Nano as an ESP32-CAM programmer and providing wiring, while explicitly requiring approval before firmware changes.
- Rechecked installed core UART mappings and the official Sense Rev2 pinout: Arduino D0/TX = nRF P1.03, D1/RX = P1.10; USB `Serial` is separate from header UART `Serial1`.
- Rechecked Arduino USB implementation: selecting 1200 baud triggers Nano bootloader handling. Planned bridge remains fixed at 115200, 8N1 and does not propagate DTR/RTS or host baud changes.
- Reviewed Ai-Thinker ESP32-CAM V1.0 manufacturer documentation via a distributor mirror, Espressif serial/boot/power guidance and Arduino VUSB guidance. Full source links and a conditional connection table are in `docs/wiring.md`.
- Documented ESP32 U0R/GPIO3 receive, U0T/GPIO1 transmit, common ground and GPIO0 low at reset for ROM download mode. UART is 3.3 V; the ESP32-CAM carrier takes 5 V on its 5V input. Actual carrier labels and supply remain physically unconfirmed.
- Documented source operating current examples (180 mA without flash lamp, 310 mA at full brightness) separately from peak capacity. Suggested reusing a regulated 5 V supply rated 1 A or more, with 2 A offering margin; no purchase is required or assumed. Suitable existing supply and accessible leads have not been confirmed. Nano 3V3 and default-disabled VUSB are not accepted power paths for this initial plan.
- Asked the user for existing power source/rating/breakout, ESP32 pin labels including GND versus GND/R, and actual Nano TX/RX markings. These physical details remain pending. No wiring should be assembled until resolved.
- Added `firmware/nano_uart_bridge/nano_uart_bridge.ino`, a binary-only fixed-115200 forwarder with bounded service chunks and no diagnostic text. Added it to the compile command allowlist. No upload command was issued.
- `./scripts/compile-nano nano_uart_bridge`: exit 0, 85,520 bytes program storage, 44,552 bytes global RAM. Build log retained in ignored `build/nano_uart_bridge/compile.log`. Vendor LF-clock warning remains; no bridge source warning observed.
- Source SHA256: `88ed60d5464d8287c2837e251153c7cfc70248f236141d87956a567ec0720d6f`; binary SHA256: `5170ad62cf4bb26ba9d95f39eff3ee98ae4ca05a3c651d96ee38da17d4baed85`.
- `bash -n scripts/compile-nano` and Git whitespace check passed. Board discovery still matches the same Nano and serial port. No serial monitor was opened during this investigation.
- Validation limits: no UART loopback, physical voltage measurement, ESP32 identification, esptool exchange or ESP32 flashing has been performed. Compiled firmware is reviewable, not proven as a programming adapter. Sensor firmware remains installed.
- Next: confirm labels and safe power, obtain explicit approval to upload the prepared bridge to the Nano, perform binary UART loopback, then assemble ESP32 wiring and try a read-only ROM `flash-id` probe. An ESP32 erase/write requires separate approval.

## 2026-12-18 — beginner visual wiring guide

- User requested images explaining the pin names and connections.
- Added a readable pin-name glossary and deterministic color-coded schematic under `docs/images/`, plus `docs/visual-guide.md` and a reproducible Python/Pillow drawing script.
- Diagrams explicitly distinguish schematic grouping from physical pin placement, mark power/label confirmation as pending, and show external ESP32 power separately from Nano USB power.
- Visually inspected both PNGs: data directions, common ground, external +5 V and removable IO0-to-ground connection match the conditional wiring plan. Reference photos/pinout links are provided for board recognition.
- Actual-board photographs are needed to identify orientation and exact printed labels before an annotated physical guide. Supply details remain unconfirmed. No hardware was connected, reset or flashed for this documentation task.
