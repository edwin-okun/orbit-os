# Orbit OS

**Nano loopback results** — The approved bridge is installed. With only TX joined to RX, `python3 scripts/check-loopback.py --chunk 32` passed at 115200 baud. The default burst test returned 192 of 256 bytes twice. Resolve the loss before using this bridge to write ESP32 firmware. Unplug USB before removing the jumper.

A DIY smart TV ecosystem using existing hardware: an LG webOS browser for graphics, an Arduino for sensing, an ESP32-CAM for Wi-Fi APIs, and optionally a Mac for hosting and storage.

## Current stage

USB bring-up and sensor firmware upload are complete on the user-confirmed Sense Rev2, using USB only. Both uploads were explicitly approved. The previous `orbit-nano-sensors-v1` firmware produced 269 reports with all five initialization groups successful and live motion, temperature/humidity, pressure, optical and microphone data. User-assisted checks produced movement, light/proximity and sound responses; all four gesture codes were detected after a focused retry. See [sensor checks](docs/sensor-tests.md) for limits.

## Layout

- `firmware/nano_diagnostics/`: onboard LED and USB JSON heartbeat.
- `firmware/nano_sensors/`: Sense Rev2 sensor diagnostic firmware.
- `firmware/nano_uart_bridge/`: installed binary bridge at 115200 baud.
- `scripts/`: local tooling and compile commands; setup never uploads.
- `docs/`: hardware evidence, wiring constraints and progress.
- `.tools/` and `build/`: ignored tools, packages and compiled artifacts.

## Development

On Apple Silicon macOS:

```sh
./scripts/setup-arduino
./scripts/arduino board list
./scripts/compile-nano
./scripts/compile-nano nano_sensors
./scripts/compile-nano nano_uart_bridge
```

Arduino CLI is sufficient for initial development; PlatformIO is optional and is not installed. Project-local directories avoid changing the machine's existing Arduino configuration. The pinned core ships Intel macOS compiler tools; both sketches compiled successfully on this Apple Silicon Mac without installing additional compatibility software in this session.

## Upload gate

Before each new firmware upload, confirm the physical board and connected wiring, refresh USB identity and serial port, inspect the exact sketch, and obtain explicit approval to replace existing firmware. Port names can change in bootloader mode. Current firmware has not been backed up and is not assumed recoverable.

The approved first upload, `firmware/nano_diagnostics`, succeeded with FQBN `arduino:mbed_nano:nano33ble`. USB serial at 115200 on `/dev/cu.usbmodem1201` emitted the expected JSON heartbeat once a second. The sketch also changes the onboard LED state every second; LED behavior has not been visually confirmed.

To monitor diagnostic firmware when installed in an interactive terminal (Ctrl-C to close):

```sh
./scripts/arduino monitor --port /dev/cu.usbmodem1201 --config baudrate=115200 --quiet
```

Example from the initial basic diagnostic firmware (subsequently replaced by sensor diagnostics):

```json
{"firmware":"orbit-nano-diagnostics-v1","uptime_ms":39019}
```

This environment required USB access outside the sandbox for uploading and monitoring. The serial monitor must remain interactive; a subprocess with closed stdin exited without capturing data.

For the earlier sensor firmware, capture the monitor output to a file, close the monitor, then validate and summarize its readings:

```sh
python3 scripts/summarize-sensors.py build/nano_sensors/serial.log
```

The summary validates raw acquisition and reports ranges and gesture counts; it does not certify calibration or directional recognition accuracy.

## ESP32-CAM programming investigation

See [bridge validation](docs/bridge-validation.md) for the revised sketch and pending hardware checks. On macOS, use `./scripts/arduino board list --json` to find the verified Nano’s USB serial number. Set `ORBIT_NANO_SERIAL` to that value or store it alone in the ignored file `.tools/nano-serial`. The loopback script refuses to send bytes without a matching device.

New to the pin names? See the [illustrated beginner guide](docs/visual-guide.md).

The Nano can potentially forward USB data to its 3.3 V UART, but cannot supply a proven ESP32 power path from the present setup. The approved bridge is installed. It forwards raw data silently. Run `python3 scripts/check-loopback.py` only with the Nano TX and RX joined and the ESP32 disconnected. The conditional wiring table, source evidence, power constraints and manual boot procedure are in [docs/wiring.md](docs/wiring.md). Actual ESP32 header labels and an existing suitable regulated 5 V supply still require confirmation before connecting the ESP32-CAM.

## Planned wallpaper

Start with the Mac hosting a local browser application for the TV. Keep the ESP32 responsible for lightweight control APIs rather than satellite image processing. Select a free, documented satellite source with explicit capture timestamps; label delayed imagery accurately and preserve the last successful image with a stale indicator. TV model, webOS version, LAN access, browser memory and image decoding limits need measurement. A browser page is not assumed to replace LG's system wallpaper or screensaver.

See [ROADMAP.md](ROADMAP.md), [hardware](docs/hardware.md), [wiring](docs/wiring.md), and [progress](docs/progress.md).
