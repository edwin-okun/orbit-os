# Onboard sensor acceptance checks

Physical Sense Rev2 identity, USB-only wiring and basic USB diagnostics were confirmed. The user explicitly approved uploading `nano_sensors`; upload and live acquisition succeeded on 2026-12-18. The user completed a tilt/rotate, light/proximity, four-direction swipe and clap sequence, then a focused gesture retry. All four gesture codes were detected in the completed capture. Observed results and limits are below.

After upload, monitor USB at 115200. Each one-second report includes initialization status; a `false` flag is a failure to initialize, not a passed test. Missing samples and null readings need investigation. Expect failures if the board is the non-Sense variant or has different sensors.

| Sensor | Manual check | Evidence to capture |
| --- | --- | --- |
| Accelerometer | Rest flat, then tilt onto another side | Gravity vector changes; magnitude approximately 1 g at rest |
| Gyroscope | Rest, then rotate gently | Near-zero stationary reading; rotation changes appropriate axes |
| Magnetometer | Rotate gently away from metal | Field vector changes; this is not a calibrated compass test |
| Temperature/humidity | Observe room readings, then hold a hand nearby | Finite, plausible values and gradual response; no calibration claim |
| Pressure | Compare a stable room baseline over several reports | Plausible kPa values without spikes; no altitude accuracy claim |
| Proximity/color | Move a hand near optical sensor, then vary lighting | Raw proximity/color response; not physical distance or lux |
| Gesture | Swipe over sensor in each direction | Codes 0=up, 1=down, 2=left, 3=right, with orientation recorded |
| Microphone | Quiet room, then clap nearby | Samples arrive and peak magnitude responds; raw PCM summary, not dB SPL |

Gesture, color and proximity share the APDS-9960; if concurrent polling starves a mode, test each using the corresponding official library example before concluding hardware failure. Microphone firmware outputs only per-second sample counts and peaks; it does not store audio.

Record actual serial output and failures in `docs/progress.md`. These checks establish basic response, not calibrated accuracy or TinyML readiness.

## Observed first assisted sequence

All initialization flags remained true. During the first 84 report intervals:

| Measurement | Observed response | Result |
| --- | --- | --- |
| Acceleration | Z changed from about -1.00 to +1.03 g while tilted | Response observed |
| Gyroscope | X ranged from about -331 to +415 degrees/s | Response observed |
| Magnetometer | All three axes varied during movement | Response observed; not calibrated |
| Temperature/humidity | 28.25–29.40°C and 59.66–77.62% RH | Data and variation observed; no reference instrument |
| Pressure | 82.6775–82.6887 kPa | Stable acquisition; no pressure stimulus or reference |
| Proximity | Raw reading changed across 0–243 | Response observed; not a distance measurement |
| Color/light | Clear channel changed across 0–42; RGB varied | Response observed; raw counts, not calibrated color/lux |
| Microphone | Approximately 16,000 samples per interval; peak increased from 15 to 19,797 | Sampling and sound response observed |
| Gesture | Two code-0 (“up”) events | Partial; down/left/right not yet detected |

One-second motion snapshots do not capture full-rate motion. Per-interval microphone peaks do not preserve audio. Environmental changes are observed responses, not a controlled accuracy test. The first sequence detected “up” only; the focused retry, with the board flat and components facing up, produced the other directions. This mixed optical polling sketch and hand position can affect recognition.

## Completed capture

- 269 firmware/status reports from uptime 11,294 through 279,464 ms; every initialization flag true.
- All expected numeric measurement streams were present and finite, with increasing uptime and nonempty microphone intervals. The replayable acquisition check passed.
- Final gesture counts: 0/up = 3; 1/down = 3; 2/left = 1; 3/right = 1.
- Final environmental ranges: 28.254–30.1575°C, 56.427–77.6172% RH and 82.6775–82.6898 kPa.
- Microphone intervals contained 15,872–16,128 samples; peak magnitudes ranged from 15 to 19,797.
- These checks establish acquisition and basic response. Gestures were not timestamp-paired to individual requested swipes, so counts do not establish direction accuracy or a recognition success rate. No pressure stimulus, reference instrument or calibration was used.
- The serial monitor was closed after capture; the sensor firmware remains running.

Full capture and the replayable raw acquisition summary are stored under ignored `build/nano_sensors/`. Use `python3 scripts/summarize-sensors.py build/nano_sensors/serial.log` after closing the monitor.
