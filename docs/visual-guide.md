# Beginner visual guide

**Nano loopback results** — The approved bridge is installed. With only TX joined to RX, `python3 scripts/check-loopback.py --chunk 32` passed at 115200 baud. The default burst test returned 192 of 256 bytes twice. Resolve the loss before using this bridge to write ESP32 firmware. Unplug USB before removing the jumper.

The approved bridge is installed. For the Nano-only test, unplug USB before joining TX and RX with a single jumper. Reconnect USB for the test.

A pin is a metal leg or electrical contact on the board. The tiny printed text beside it identifies its function. Use those labels rather than counting pins from an unfamiliar picture.

![Pin names and meanings](images/pin-names.png)

The two essential data connections cross functions: Nano transmit (TX) goes to ESP32 receive (U0R), and ESP32 transmit (U0T) goes to Nano receive (RX). GND provides a shared electrical reference and power return. The external 5 V supply powers the ESP32-CAM carrier; the data pins remain 3.3 V. IO0 is the letter I, letter O, then the number zero; connecting it to GND at reset selects the ESP32 ROM downloader.

![Conditional bridge connection diagram](images/bridge-connections.png)

This is a schematic with pins grouped by function, not a physical board layout. Leave the ESP32 disconnected. Actual ESP32 labels, Nano TX/RX markings and the available power source still need confirmation; the bridge still loses data in burst tests.

## Recognize the actual boards

- [Official Arduino Nano 33 BLE Sense Rev2 reference photograph](https://store.arduino.cc/cdn/shop/files/ABX00069_02.front_998x749.jpg?v=1727100949)
- [Official Arduino Rev2 pinout drawing](https://docs.arduino.cc/resources/pinouts/ABX00069-full-pinout.pdf)
- [ESP32-CAM reference photo and pin labels, SunFounder](https://docs.sunfounder.com/projects/galaxy-rvr/en/latest/hardware/cpn_esp_32_cam.html)

Reference photos do not establish the user's carrier-board revision. Obtain clear photos of both sides of each actual board, with header labels readable, plus the proposed power adapter's output label and output connector. Keep the ESP32 disconnected from power while photographing and do not remove its camera ribbon. Use the photos to confirm orientation before preparing an annotated physical wiring guide.

## Sources and reproduction

The connection diagram follows the installed Nano core and the verified references in [wiring.md](wiring.md). Source guidance: [Espressif UART electrical connections](https://docs.espressif.com/projects/esptool/en/latest/esp32/esptool/serial-connection.html), [boot-mode selection](https://docs.espressif.com/projects/esptool/en/latest/esp32/advanced-topics/boot-mode-selection.html), and the [Ai-Thinker ESP32-CAM board specification](https://static.distyparts.com/disty-files/datasheets/80/65/09/8065092-1597-1687-ND.pdf).

The images were drawn deterministically with Python/Pillow, using `python3 scripts/draw-wiring-guide.py` (requires Pillow and the macOS Arial fonts). They were visually inspected for readable labels and matching connections. No firmware was changed to create this guide.
