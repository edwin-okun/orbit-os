"""Run only with the Nano bridge installed and TX connected solely to RX."""
import argparse
import os
from pathlib import Path
import re
import select
import subprocess
import termios
import time
import tty


def nano_port():
    serial_file = Path(__file__).resolve().parents[1] / ".tools" / "nano-serial"
    expected = os.environ.get("ORBIT_NANO_SERIAL")
    if not expected and serial_file.is_file():
        expected = serial_file.read_text().strip()
    if not expected:
        raise SystemExit("Set ORBIT_NANO_SERIAL to the verified Nano USB serial number")
    info = subprocess.check_output([
        "ioreg", "-r", "-c", "IOUSBHostDevice", "-n", "Nano 33 BLE", "-l", "-w", "0"
    ], timeout=8, text=True)
    serials = re.findall('"kUSBSerialNumberString" = "([^"]+)"', info)
    if serials != [expected] or '"idProduct" = 32858' not in info or '"idVendor" = 9025' not in info:
        raise SystemExit("Unexpected USB identity")
    matches = re.findall('"IOCalloutDevice" = "(/dev/cu.usbmodem[0-9]+)"', info)
    if len(matches) != 1:
        raise SystemExit("Expected exactly one matching Orbit Nano. Check USB.")
    return matches[0]


def exchange(fd, payload):
    if os.write(fd, payload) != len(payload):
        raise SystemExit("Incomplete USB write")
    received = bytearray()
    deadline = time.monotonic() + 3
    while len(received) < len(payload):
        remaining = deadline - time.monotonic()
        if remaining <= 0 or not select.select([fd], [], [], remaining)[0]:
            break
        chunk = os.read(fd, 4096)
        if not chunk:
            break
        received.extend(chunk)
    if received != payload:
        mismatch = next((i for i, (a, b) in enumerate(zip(payload, received)) if a != b),
                        min(len(payload), len(received)))
        raise SystemExit(f"FAIL: received {len(received)} of {len(payload)} bytes, "
                         f"first mismatch at batch offset {mismatch} (zero-based)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chunk", type=int, choices=[16, 32, 64, 128, 256, 1024], default=1024)
    size = parser.parse_args().chunk
    port = nano_port()
    print(port, "115200 8N1")
    fd = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    try:
        os.set_blocking(fd, True)
        tty.setraw(fd)
        settings = termios.tcgetattr(fd)
        settings[4] = settings[5] = termios.B115200
        termios.tcsetattr(fd, termios.TCSANOW, settings)
        time.sleep(0.4)
        if select.select([fd], [], [], 1.2)[0]:
            raise SystemExit("Unexpected incoming data before test. Check wiring and firmware.")
        ramp = bytes(range(256)) * 2
        bursts = [ramp[:n] for n in (63, 64, 65, 192, 193, 255, 256, 257)]
        for payload in (b"Orbit loopback", *bursts, os.urandom(1024)):
            for offset in range(0, len(payload), size):
                exchange(fd, payload[offset:offset + size])
            print(f"PASS: {len(payload)} bytes returned exactly, batch limit {size}")
        if select.select([fd], [], [], 0.25)[0]:
            raise SystemExit("Unexpected trailing data")
        print("PASS: no extra bytes")
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()
