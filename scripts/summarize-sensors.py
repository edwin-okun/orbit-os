#!/usr/bin/env python3
"""Validate a completed sensor serial log and summarize observed raw readings.

This checks data acquisition, not calibration or physical gesture accuracy.
Stop the serial monitor before running this script.
"""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path


def summarize(path):
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    measurements = defaultdict(list)
    statuses = []
    firmware_reports = 0
    for row in rows:
        if row.get("firmware") == "orbit-nano-sensors-v1":
            firmware_reports += 1
        elif row.get("type") == "sensor_status":
            statuses.append(row)
        elif "type" in row:
            value = row.get("xyz", row.get("value"))
            numbers = value if isinstance(value, list) else [value]
            if not numbers or not all(
                isinstance(number, (int, float)) and math.isfinite(number)
                for number in numbers
            ):
                raise ValueError("Invalid numeric reading: " + repr(row))
            measurements[row["type"]].append(numbers)

    required = {
        "uptime_ms", "acceleration_g", "gyroscope_dps", "magnetic_field_uT",
        "temperature_c", "humidity_percent", "pressure_kPa", "proximity_raw",
        "color_rgb_raw", "color_clear_raw", "microphone_samples", "microphone_peak_raw",
    }
    if not firmware_reports or not statuses or required - measurements.keys():
        raise ValueError("Missing firmware, status, or expected measurement streams")
    flags = ("imu", "climate", "pressure", "optical", "microphone")
    if not all(row.get(flag) is True for row in statuses for flag in flags):
        raise ValueError("At least one sensor failed initialization")
    uptimes = [values[0] for values in measurements["uptime_ms"]]
    if len(uptimes) < 5 or any(b <= a for a, b in zip(uptimes, uptimes[1:])):
        raise ValueError("Insufficient reports or non-increasing uptime")
    if any(values[0] <= 0 for values in measurements["microphone_samples"]):
        raise ValueError("Microphone reported an empty sample interval")

    ranges = {}
    for name, values in sorted(measurements.items()):
        axes = len(values[0])
        if any(len(value) != axes for value in values):
            raise ValueError("Inconsistent dimensions: " + name)
        ranges[name] = {
            "count": len(values),
            "min": [min(value[axis] for value in values) for axis in range(axes)],
            "max": [max(value[axis] for value in values) for axis in range(axes)],
        }
    return {
        "acquisition_check": "PASS",
        "firmware_reports": firmware_reports,
        "status_reports": len(statuses),
        "all_initialization_flags_true": True,
        "gesture_counts": dict(Counter(int(value[0]) for value in measurements["gesture_code"])),
        "measurements": ranges,
        "limits": "Raw acquisition only; physical response interpretation and calibration are separate.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    arguments = parser.parse_args()
    print(json.dumps(summarize(arguments.log), indent=2))
