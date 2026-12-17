# Hardware inventory and evidence

**Nano loopback results** — The approved bridge is installed. With only TX joined to RX, `python3 scripts/check-loopback.py --chunk 32` passed at 115200 baud. The default burst test returned 192 of 256 bytes twice. Resolve the loss before using this bridge to write ESP32 firmware. Unplug USB before removing the jumper.

## Photo inspection on 2026-12-18

The user has a Micro-USB cable attached to the Nano. The photos show the Nano component side, the ESP32-S shield and ESP32-CAM reset button, a solderless breadboard, jumper wires, two ultrasonic boards, LEDs, buzzers, router and external drive. The ESP32-CAM header labels and Nano underside markings are unreadable in these views. No separate regulated 5 V connection to the ESP32-CAM is evident. Keep it disconnected for the Nano-only test.

## Mac: inspected 2026-12-18

| Item | Observation |
| --- | --- |
| OS | macOS 27.2.1, build 26B131 |
| Architecture | arm64 |
| Command Line Tools | `/Library/Developer/CommandLineTools` |
| Homebrew | 7.0.21 at `/opt/homebrew/bin/brew` |
| Python | System Python 3.9.6; uv 0.10.0 available |
| Node | v24.21.0 executable available |
| Arduino CLI | Initially absent; project-local 1.6.1 installed |
| PlatformIO | Neither `pio` nor `platformio` found; optional |
| Git | Existing empty repository on `main`; no commits or project files initially |

## USB evidence

`ioreg -p IOUSB` and `system_profiler SPUSBHostDataType` identify an Arduino device behind a USB 2.0 hub:

| Field | Value |
| --- | --- |
| USB product | Nano 33 BLE |
| Vendor/product ID | 0x2341 / 0x805A |
| Callout port | `/dev/cu.usbmodem1201` |
| Dial-in port | `/dev/tty.usbmodem1201` |

`system_profiler SPUSBDataType` exited successfully with no output; this Mac advertises `SPUSBHostDataType` instead. No separate ESP32 programming adapter or StoreJet disk appeared in this USB inventory. This does not establish whether other hardware is powered or network-connected.

USB identity establishes the Nano 33 BLE family, not the Sense variant or PCB revision. The user subsequently confirmed Sense Rev2 identity and USB-only wiring; exact header SKU was not specified (ABX00069 without headers / ABX00070 with headers). The [official Rev2 datasheet](https://docs.arduino.cc/resources/datasheets/ABX00069-datasheet.pdf) lists BMI270/BMM150 motion sensing, HS3003 temperature/humidity, LPS22HB pressure, APDS-9960 optical/gesture sensing and a digital microphone. It specifies 3.3 V I/O, without 5 V tolerance.

## User-provided inventory, not yet physically validated

Arduino Nano 33 BLE Sense Rev2; AI-Thinker ESP32-CAM (ESP32-S); XPON HG8546M router; Transcend StoreJet 1 TB HDD; two HC-SR04 sensors; breadboard, jumper wires, LEDs, buzzers; Micro-USB data cable; LG Smart TV.

Unknown: ESP32-CAM board revision and supply arrangement, HC-SR04 variant, available resistors or level shifting, router USB port/firmware/storage support, HDD filesystem/power, TV model/year/webOS version. Do not infer these from product family names.

### ESP32-CAM documentation check — 2026-12-18

The Ai-Thinker V1.0 board specification calls for 5 V power; U0R is UART0 receive (GPIO3), U0T is UART0 transmit (GPIO1), and GPIO0 selects download mode when held low at reset. UART uses 3.3 V logic. Actual carrier revision, GND versus GND/R markings, reset access, supply rating and safe power breakout remain unconfirmed. User confirmation was requested. The conditional wiring plan is in `wiring.md`; nothing has been connected or flashed as part of the bridge investigation.

## Runtime confirmation — 2026-12-18

After explicit user approval, the bootloader identified the processor as `nRF52840-QIAA` and accepted the basic diagnostic binary. The board returned with the same USB serial and `/dev/cu.usbmodem1201` port. Captured 21 `orbit-nano-diagnostics-v1` USB serial heartbeats at 115200, with reported uptime from 39,019 to 59,019 ms in exact 1,000 ms increments. This establishes firmware execution and device-to-host USB communication. Host command reception, LED appearance and onboard sensor readings have not been tested.

Subsequently, the user observed the basic diagnostic LED blinking and explicitly approved sensor diagnostics. Uploaded `orbit-nano-sensors-v1` successfully to the same USB identity. All sensor initialization flags were true across 269 reports, and motion, environmental, optical and microphone streams were acquired. User-assisted physical actions produced measurable responses. The completed capture contains all four gesture codes: up 3, down 3, left 1, right 1. Calibration and gesture accuracy remain unverified. See `sensor-tests.md` and `progress.md` for evidence and limits. The board remains USB-only; no ESP32 or external sensor wiring was added.
