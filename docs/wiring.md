# Wiring and electrical constraints

**Nano loopback results** — The approved bridge is installed. With only TX joined to RX, `python3 scripts/check-loopback.py --chunk 32` passed at 115200 baud. The default burst test returned 192 of 256 bytes twice. Resolve the loss before using this bridge to write ESP32 firmware. Unplug USB before removing the jumper.

For illustrated label definitions and a schematic, start with the [beginner visual guide](visual-guide.md). Its pin placement is schematic, not a physical layout of the user's boards.

## Current approved test arrangement

Only the Arduino's Micro-USB data connection is needed for the first diagnostics. The user confirmed that it is a Sense Rev2 connected only by USB, with no jumpers. For loopback, unplug USB and join only TX and RX on the Nano. Reconnect USB for testing. Keep the ESP32 disconnected.

The Nano uses 3.3 V GPIO and must not receive 5 V signals. Its 5 V header depends on the USB power jumper; do not assume it is an enabled supply. See the [official datasheet](https://docs.arduino.cc/resources/datasheets/ABX00069-datasheet.pdf) and [pinout](https://docs.arduino.cc/resources/pinouts/ABX00069-full-pinout.pdf).

## Nano as an ESP32 programmer: verified mappings, pending physical confirmation

The Nano's USB is native to its microcontroller. The Uno technique of holding the processor in reset to expose an independent USB-to-UART adapter does not apply. Prepared `firmware/nano_uart_bridge/nano_uart_bridge.ino` forwards USB `Serial` to hardware `Serial1`. The approved bridge has replaced sensor firmware.

Espressif requires **3.3 V UART**, crossed transmit/receive and common ground ([serial connection](https://docs.espressif.com/projects/esptool/en/latest/esp32/esptool/serial-connection.html)). Entering the ESP32 ROM loader requires GPIO0 low at reset ([boot mode](https://docs.espressif.com/projects/esptool/en/latest/esp32/advanced-topics/boot-mode-selection.html)). Native-USB reset behavior and bridge buffering need testing; do not assume DTR/RTS controls are forwarded.

Power is a separate blocker. Espressif warns that Arduino/USB-adapter 3.3 V outputs are not a reliable ESP power source ([power troubleshooting](https://docs.espressif.com/projects/esptool/en/latest/esp32/troubleshooting.html)). Do not power the ESP32-CAM from the Nano's GPIO or 3.3 V pin. Avoid back-powering either board through signal pins. The conditional plan below applies only after confirming the actual ESP32-CAM pin labels and available regulated supply. Do not connect the boards yet.

Nano UART mapping was inspected locally: core `arduino:mbed_nano@4.6.0`, `variants/ARDUINO_NANO33BLE/pins_arduino.h`, defines `PIN_SERIAL_RX=1` and `PIN_SERIAL_TX=0`. The official Rev2 pinout labels D1/RX and D0/TX accordingly. Verify these against the actual board markings before use rather than copying another Nano model's wiring.

### Evidence and power budget

- Local `variant.cpp` additionally maps D0/TX to nRF P1.03 and D1/RX to P1.10. Some Arduino tutorial text uses a different D0/RX convention; use the installed core plus the [Rev2 pinout](https://docs.arduino.cc/resources/pinouts/ABX00069-full-pinout.pdf), then confirm physical TX/RX markings.
- The [Ai-Thinker ESP32-CAM V1.0 specification, manufacturer document mirrored by a distributor](https://static.distyparts.com/disty-files/datasheets/80/65/09/8065092-1597-1687-ND.pdf) specifies a 5 V board supply, and example operating currents of 180 mA without the flash lamp and 310 mA at maximum lamp brightness. These are not supply peak-current guarantees. Its pinout/minimum-system diagram identifies U0R and U0T.
- Espressif's [chip supply guidelines](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/schematic-checklist.html) call for at least 500 mA capacity at the chip's regulated 3.3 V rail. This is distinct from the complete ESP32-CAM board's 5 V input.
- Practical supply choice: reuse a regulated 5 V supply rated at least 1 A; an existing 5 V/2 A USB adapter offers more headroom. This is an engineering allowance, not a claim that the board continuously draws 1–2 A. Safe accessible output leads or a suitable breakout are required; an adapter's label alone does not provide a breadboard connection.
- Do not use the Nano's VUSB/5V header as the initial ESP32 supply. Arduino confirms the Sense Rev2 [VUSB jumper is normally open](https://support.arduino.cc/hc/en-us/articles/360014779679-Supply-USB-power-via-the-VUSB-VBUS-or-5V-pin-on-Nano-boards). Enabling it requires soldering, and USB hub/cable current and voltage drop would still need verification. No soldering or supply modification is proposed now.
- Do not feed 5 V into either board's 3V3 or UART pins. Do not feed a higher-voltage router adapter into the ESP32's 5V pin. Leave the ESP32-CAM VCC output-selection pin unused.
- Clone boards may label the pin beside U0T `GND/R`, meaning it may act as reset. Use the verified GND adjacent to the 5V input instead; see the [board revision discussion and pinout](https://deepbluembedded.com/esp32-cam-pinout-datasheet-schematic/). ESP32-S on the radio module alone does not establish the carrier-board revision.

### Conditional connection plan — both boards unpowered during assembly

Only after supply, board labels and bridge upload/loopback have been confirmed:

| From | To | Purpose |
| --- | --- | --- |
| Nano D0 / TX (`Serial1`, P1.03) | ESP32-CAM U0R / GPIO3 | Host-to-ESP32 data, 3.3 V logic |
| Nano D1 / RX (`Serial1`, P1.10) | ESP32-CAM U0T / GPIO1 | ESP32-to-host data, 3.3 V logic |
| Nano GND | ESP32-CAM verified GND beside 5V | Common signal reference |
| Regulated external +5 V | ESP32-CAM 5V | Board power |
| External supply negative/GND | Same ESP32-CAM verified GND | Power return/common ground |
| ESP32-CAM IO0 / GPIO0 | Same verified GND, removable jumper | Select ROM download mode at reset |

Power the Nano through its Mac USB cable. No positive power connection joins the Nano and ESP32-CAM; only UART and ground join them. No logic-level converter is required for this verified 3.3 V-to-3.3 V UART arrangement. Keep leads short, remove the microSD card for initial testing, and leave other ESP32 pins unconnected. Do not add connections to the Nano RESET pin or assume USB DTR/RTS appear on GPIO pins.

### Bring-up sequence after approval and hardware confirmation

1. With the ESP32 disconnected and USB unplugged, join Nano TX to Nano RX. Reconnect USB and run `python3 scripts/check-loopback.py`. Verify exact binary round trips, including bytes 0x00–0xFF, before attaching an ESP32. Unplug USB before removing the loopback jumper.
2. With both boards unpowered, assemble the conditional table, including GPIO0-to-GND. Confirm polarity and supply voltage; a multimeter check is preferred before connecting the ESP32. Do not infer voltage or polarity from wire color alone.
3. Apply the verified supplies. Do not leave one board unpowered while the other drives its UART pins. With both powered, press and release the ESP32-CAM's actual reset button with GPIO0 held low. Do not substitute the Nano reset button. If the ESP32 has no verified reset button, resolve a safe reset method first.
4. At 115200, observe ESP32 boot messages if available. Close the monitor before using esptool. The bridge has no text banner and forwards binary data unchanged.
5. Use a read-only identity/flash identification probe before any ESP32 erase or write. For esptool v5 syntax, the planned command is below; esptool has not been installed or this probe run in this session:

   ```sh
   esptool --chip esp32 --port /dev/cu.usbmodem1201 --baud 115200 \
     --before no-reset --after no-reset --no-stub flash-id
   ```

   The [reset options](https://docs.espressif.com/projects/esptool/en/latest/esp32/esptool/advanced-options.html) avoid unsupported DTR/RTS boot automation. `--no-stub` uses the ROM loader. Keep the baud rate at 115200: this bridge does not follow host baud-rate changes, so an automatic higher upload speed would fail. The Nano core's USB code also treats 1200 baud as its own bootloader trigger; do not use 1200 baud for bridge monitoring.
6. If identification succeeds, record the exact ESP32 variant and flash capacity. Obtain explicit approval before any ESP32 firmware replacement. After eventual programming, disconnect GPIO0 from GND and press ESP32 reset to run its application. If resuming the existing application after a read-only probe, the same GPIO0-release/reset sequence applies without any flash write.

Compilation proves the bridge uses valid core APIs; it does not prove binary integrity, esptool synchronization, flash programming reliability or power stability. Those remain hardware tests.

## HC-SR04

Do not connect Echo directly to either board until the exact sensor variant and output voltage are verified. A conventional 5 V HC-SR04 may require a divider or level shifter, and suitable parts are not confirmed in the inventory. Start learning with onboard sensors instead.

## Router and HDD

Do not modify router firmware, enable public exposure or format the HDD. Check the actual router's ports and firmware features before proposing USB storage. A router model name alone does not prove NAS support.
