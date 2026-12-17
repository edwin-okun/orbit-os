# USB-to-UART bridge validation

The installed first version echoed short messages and passed with the Mac waiting for each 32-byte batch. Twice, a single 256-byte request returned 192 bytes. The original tester recorded the first 16 bytes and received length, so the location of the loss is unknown.

## What changed

The pinned Arduino Mbed Nano 4.6.0 core delays for 1 ms in the USB serial boolean conversion. The original sketch checked that condition for each return batch. It also discarded each batch after one write. In the core, the UART bulk write reports the requested size for any result except -1, and the USB bulk wrapper advances without checking the send result. These are plausible contributors. A 64-byte deficit alone cannot establish which layer lost the bytes.

The revised bridge queues 2,048 bytes per direction, reads only when space is available, and uses the core's nonblocking USB send count to retain pending bytes. It uses up to eight single-byte UART writes per poll and checks each result. It stays at 115200 baud, 8N1, without extra protocol bytes. The USB API is specific to the pinned core. A prolonged host stall can still overflow UART receive capacity because there is no hardware flow control.

## Repeatable checks

Run from the project root with a C++14 compiler.

```sh
mkdir -p build
clang++ -std=c++14 -Wall -Wextra -Werror -fsanitize=address,undefined tests/bridge.cpp -o build/bridge-test
build/bridge-test
./scripts/compile-nano nano_uart_bridge
```

The host simulation passed 16,385 bytes in each direction through multiple queue wraps with forced partial and zero writes. A disconnect during transfer also cleared pending data in the test. The simulation models the port API and cannot verify USB driver timing or the physical UART.

## Physical retest pending

1. Obtain approval before replacing the installed firmware. Upload with only the Nano connected by USB.
2. Unplug USB, join only TX to RX on that Nano, then reconnect USB. Keep the ESP32-CAM disconnected.
3. Run `python3 scripts/check-loopback.py` using the verified board serial as described in the README. Require exact echoes across all burst sizes and no extra data. Repeat with fresh random data. Use `--chunk 32` for a paced comparison.
4. Unplug USB before removing the jumper. A successful loopback still leaves ESP32 power and bootloader communication to verify separately.
